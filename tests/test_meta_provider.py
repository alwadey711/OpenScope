import asyncio
import pytest
from fastapi.testclient import TestClient
from app import meta_provider
from app.main import app


def test_username_validation_and_unconfigured_provider(monkeypatch):
    assert meta_provider.valid_username('@sample.user') == 'sample.user'
    with pytest.raises(ValueError):
        meta_provider.valid_username('bad/name')
    for key in ('META_APP_ID', 'META_APP_SECRET', 'META_REDIRECT_URI'):
        monkeypatch.delenv(key, raising=False)
    client = TestClient(app)
    assert client.get('/api/provider/status').json()['configured'] is False
    assert client.get('/api/profile/sample.user').status_code == 503


def test_business_discovery_maps_only_public_metadata(monkeypatch):
    async def fake_get(path, token, **params):
        assert 'business_discovery.username(sample.user)' in params['fields']
        return {'business_discovery': {'username': 'sample.user', 'name': 'Sample', 'followers_count': 42, 'media_count': 3}}
    monkeypatch.setattr(meta_provider, 'graph_get', fake_get)
    result = asyncio.run(meta_provider.public_profile('123', 'server-token', 'sample.user'))
    assert result['kind'] == 'public'
    assert result['followers'] == 42
    assert result['posts'] == []
    assert result['metrics']['engagement'] is None


def test_authorized_analytics_uses_returned_media(monkeypatch):
    async def fake_get(path, token, **params):
        if path.endswith('/media'):
            return {'data': [{'caption': 'Hello #Test', 'timestamp': '2026-01-01T00:00:00+0000', 'like_count': 10, 'comments_count': 2}]}
        return {'username': 'owner', 'followers_count': 100, 'media_count': 8}
    monkeypatch.setattr(meta_provider, 'graph_get', fake_get)
    result = asyncio.run(meta_provider.owner_analytics('123', 'server-token'))
    assert result['kind'] == 'live'
    assert result['metrics']['posts'] == 1
    assert result['metrics']['interactions'] == 12
    assert result['metrics']['engagement'] == 12.0
    assert result['hashtags'] == [{'tag': '#test', 'count': 1}]


def test_oauth_start_uses_state_and_configured_scopes(monkeypatch):
    from urllib.parse import parse_qs, urlparse
    monkeypatch.setenv('META_APP_ID', 'synthetic-id')
    monkeypatch.setenv('META_APP_SECRET', 'synthetic-secret')
    monkeypatch.setenv('META_REDIRECT_URI', 'http://testserver/api/auth/callback')
    response = TestClient(app).get('/api/auth/start', follow_redirects=False)
    assert response.status_code in (302, 307)
    url = urlparse(response.headers['location'])
    query = parse_qs(url.query)
    assert url.hostname == 'www.facebook.com'
    assert query['client_id'] == ['synthetic-id']
    assert query['state'][0]
    assert 'openscope_oauth_state=' in response.headers['set-cookie']
    assert 'instagram_basic' in query['scope'][0]
    assert 'instagram_manage_insights' in query['scope'][0]
    assert 'synthetic-secret' not in response.headers['location']


def test_oauth_start_uses_saved_business_login_configuration(monkeypatch):
    from urllib.parse import parse_qs, urlparse
    monkeypatch.setenv('META_APP_ID', 'synthetic-id')
    monkeypatch.setenv('META_APP_SECRET', 'synthetic-secret')
    monkeypatch.setenv('META_REDIRECT_URI', 'http://testserver/api/auth/callback')
    monkeypatch.setenv('META_LOGIN_CONFIG_ID', 'synthetic-config')
    response = TestClient(app).get('/api/auth/start', follow_redirects=False)
    query = parse_qs(urlparse(response.headers['location']).query)
    assert query['config_id'] == ['synthetic-config']
    assert 'scope' not in query


def test_public_mode_disables_server_archive_upload(monkeypatch):
    monkeypatch.setenv('ENABLE_LOCAL_IMPORT_API', '0')
    response = TestClient(app).post('/api/import', files={'file': ('x.zip', b'zip', 'application/zip')})
    assert response.status_code == 404
