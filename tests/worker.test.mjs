import {test} from 'node:test';
import assert from 'node:assert/strict';
import worker from '../worker/index.js';

function fixture() {
  const values = new Map();
  const env = {
    META_APP_ID: '123', META_APP_SECRET: 'test-secret',
    SESSION_KV: {
      get: async key => values.get(key) ?? null,
      put: async (key, value) => { values.set(key, value); },
      delete: async key => { values.delete(key); }
    },
    ASSETS: {fetch: async () => new Response('static page')}
  };
  return {env, values};
}

test('OAuth start uses a one-time browser state and only read scopes', async () => {
  const {env, values} = fixture();
  const response = await worker.fetch(new Request('https://example.workers.dev/api/auth/start'), env);
  assert.equal(response.status, 302);
  const auth = new URL(response.headers.get('location'));
  assert.equal(auth.searchParams.get('client_id'), '123');
  assert.equal(auth.searchParams.get('redirect_uri'), 'https://example.workers.dev/api/auth/callback');
  assert.equal(auth.searchParams.get('scope'), 'pages_show_list,pages_read_engagement,instagram_basic');
  assert.equal(auth.searchParams.has('client_secret'), false);
  assert.match(response.headers.get('set-cookie'), /HttpOnly; Secure; SameSite=Lax/);
  assert.equal(values.size, 1);
});

test('OAuth callback rejects missing state and protected data requires a session', async () => {
  const {env} = fixture();
  const callback = await worker.fetch(new Request('https://example.workers.dev/api/auth/callback?code=abc&state=wrong'), env);
  assert.equal(callback.status, 400);
  const profile = await worker.fetch(new Request('https://example.workers.dev/api/profile/example'), env);
  assert.equal(profile.status, 401);
});

test('static assets remain independent of Meta configuration', async () => {
  const {env} = fixture();
  delete env.META_APP_SECRET;
  const page = await worker.fetch(new Request('https://example.workers.dev/'), env);
  assert.equal(await page.text(), 'static page');
  const status = await worker.fetch(new Request('https://example.workers.dev/api/provider/status'), env);
  assert.equal((await status.json()).configured, false);
});
