import io
import json
import zipfile

import pytest
from fastapi import HTTPException

from app.main import parse_archive


def archive(entries):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name, value in entries.items():
            z.writestr(name, value if isinstance(value, str) else json.dumps(value))
    return out.getvalue()


def test_reads_common_owner_export_files():
    raw = archive({
        "your_instagram_activity/content/posts_1.json": {"media": [
            {"title": "Morning coffee #coffeetime", "creation_timestamp": 1735689600},
            {"title": "A quiet afternoon #slowliving", "creation_timestamp": 1735689600},
        ]},
        "your_instagram_activity/comments/post_comments_1.json": {"comments": [
            {"string_list_data": [{"value": "Lovely photo", "timestamp": 1735689600}]}
        ]},
        "your_instagram_activity/likes/liked_posts.json": {"likes": [
            {"title": "some_account", "string_list_data": [{"timestamp": 1735689600}]}
        ]},
    })
    result = parse_archive(raw)
    assert result["metrics"]["posts"] == 2
    assert result["metrics"]["comments"] == 1
    assert result["metrics"]["likes"] == 1
    assert {x["tag"] for x in result["hashtags"]} == {"#coffeetime", "#slowliving"}
    assert result["metrics"]["engagement"] is None


def test_rejects_non_zip():
    with pytest.raises(HTTPException) as err:
        parse_archive(b"not a zip")
    assert err.value.status_code == 400


def test_rejects_zip_without_json():
    with pytest.raises(HTTPException) as err:
        parse_archive(archive({"readme.txt": "no account records"}))
    assert err.value.status_code == 400


def test_local_api_health_and_origin_guard():
    from fastapi.testclient import TestClient
    from app.main import app

    client = TestClient(app)
    assert client.get("/api/health").json() == {"ok": True}
    response = client.post(
        "/api/import",
        files={"file": ("archive.zip", b"not a zip", "application/zip")},
        headers={"origin": "https://attacker.example"},
    )
    assert response.status_code == 403


def test_local_api_imports_synthetic_zip():
    from fastapi.testclient import TestClient
    from app.main import app

    client = TestClient(app)
    raw = archive({"media/posts_1.json": {"media": [{"title": "Owner caption #test"}]}})
    response = client.post(
        "/api/import",
        files={"file": ("archive.zip", raw, "application/zip")},
        headers={"origin": "http://testserver"},
    )
    assert response.status_code == 200
    assert response.json()["metrics"]["posts"] == 1
