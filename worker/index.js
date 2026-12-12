// Official Meta Graph API adapter for Cloudflare Workers. Secrets stay in Worker bindings.
const GRAPH = 'https://graph.facebook.com/v27.0';
const LOGIN = 'https://www.facebook.com/v27.0/dialog/oauth';
const SCOPE = 'pages_show_list,pages_read_engagement,instagram_basic,instagram_manage_insights';
const encoder = new TextEncoder();
const attempts = new Map();

function json(body, status = 200) {
  return new Response(JSON.stringify(body), {status, headers: {
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'no-referrer'
  }});
}
function error(message, status) { return json({detail: message}, status); }
function cookie(request, key) {
  const raw = request.headers.get('Cookie') || '';
  const found = raw.split(';').map(x => x.trim()).find(x => x.startsWith(key + '='));
  return found ? found.slice(key.length + 1) : '';
}
function token() {
  const bytes = crypto.getRandomValues(new Uint8Array(32));
  return Array.from(bytes, x => x.toString(16).padStart(2, '0')).join('');
}
async function digest(value) {
  const bytes = await crypto.subtle.digest('SHA-256', encoder.encode(value));
  return Array.from(new Uint8Array(bytes), x => x.toString(16).padStart(2, '0')).join('');
}
function cookieHeader(key, value, seconds) {
  return `${key}=${value}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=${seconds}`;
}
function configured(env) { return Boolean(env.META_APP_ID && env.META_APP_SECRET && env.SESSION_KV); }
function rateLimit(request) {
  const ip = request.headers.get('CF-Connecting-IP') || 'unknown';
  const now = Date.now();
  const prior = (attempts.get(ip) || []).filter(t => now - t < 60000);
  if (prior.length >= 20) return false;
  prior.push(now); attempts.set(ip, prior);
  if (attempts.size > 1000) attempts.clear();
  return true;
}
async function graph(path, accessToken, params = {}) {
  const url = new URL(`${GRAPH}/${path}`);
  Object.entries(params).forEach(([k,v]) => url.searchParams.set(k, String(v)));
  let response;
  try { response = await fetch(url, {headers: {Authorization: `Bearer ${accessToken}`}}); }
  catch { throw new Error('Meta is temporarily unavailable. Try again later.'); }
  if (!response.ok) throw new Error('Meta did not grant access to this data. Check account permissions.');
  let body;
  try { body = await response.json(); } catch { throw new Error('Meta returned an unreadable response.'); }
  if (body.error) throw new Error('Meta did not grant access to this data. Check account permissions.');
  return body;
}
async function session(request, env) {
  const id = cookie(request, 'openscope_session');
  if (!/^[a-f0-9]{64}$/.test(id)) return null;
  const raw = await env.SESSION_KV.get('session:' + await digest(id));
  if (!raw) return null;
  try { return JSON.parse(raw); } catch { return null; }
}
function validUsername(raw) {
  const name = raw.replace(/^@/, '');
  return /^[A-Za-z0-9._]{1,30}$/.test(name) ? name : null;
}
function now() { return new Date().toISOString(); }
function analytics(profile, media) {
  const posts = [], hashtags = new Map(), timeline = new Map();
  for (const item of (media.data || [])) {
    const caption = String(item.caption || '').slice(0, 1200);
    const date = String(item.timestamp || '').slice(0, 10);
    const likes = item.like_count ?? null, comments = item.comments_count ?? null;
    posts.push({date, caption, likes, comments});
    for (const tag of caption.match(/(?<!\w)#[\w\u0600-\u06ff]+/gu) || []) {
      const key = tag.toLowerCase(); hashtags.set(key, (hashtags.get(key) || 0) + 1);
    }
    if (date) timeline.set(date, (timeline.get(date) || 0) + (likes || 0) + (comments || 0));
  }
  const interactions = posts.reduce((n,p) => n + (p.likes || 0) + (p.comments || 0), 0);
  const followers = profile.followers_count ?? null;
  const engagement = followers && posts.length ? Math.round(interactions / posts.length / followers * 10000) / 100 : null;
  return {
    kind: 'live', source: 'Meta Graph API · authorized Instagram Professional account', retrievedAt: now(),
    coverage: `Latest ${posts.length} media returned by Meta (up to 25); metrics use available like/comment counts. Engagement uses current follower count and sampled posts.`,
    username: profile.username, name: profile.name ?? null, bio: profile.biography ?? null,
    followers, mediaCount: profile.media_count ?? null,
    metrics: {posts: posts.length, comments: null, likes: null, interactions, engagement},
    posts, comments: [], likes: [],
    hashtags: [...hashtags].sort((a,b) => b[1]-a[1]).slice(0,12).map(([tag,count]) => ({tag,count})),
    timeline: [...timeline].sort((a,b) => a[0].localeCompare(b[0])).map(([date,count]) => ({date,count}))
  };
}
async function api(request, env) {
  const url = new URL(request.url), path = url.pathname;
  if (path === '/api/health') return json({ok:true});
  if (path === '/api/provider/status') {
    const record = env.SESSION_KV ? await session(request, env) : null;
    return json({configured: configured(env), connected: Boolean(record), provider: 'Meta Graph API · Professional accounts'});
  }
  if (path === '/api/auth/start' && request.method === 'GET') {
    if (!rateLimit(request)) return error('Too many live requests. Try again shortly.', 429);
    if (!configured(env)) return error('Meta authorization is not configured on this server.', 503);
    const state = token();
    await env.SESSION_KV.put('state:' + await digest(state), '1', {expirationTtl: 600});
    const redirect = `${url.origin}/api/auth/callback`;
    const auth = new URL(LOGIN);
    for (const [k,v] of Object.entries({client_id: env.META_APP_ID, redirect_uri: redirect,
        response_type: 'code', state})) auth.searchParams.set(k,v);
    if (env.META_LOGIN_CONFIG_ID) auth.searchParams.set('config_id', env.META_LOGIN_CONFIG_ID);
    else auth.searchParams.set('scope', SCOPE);
    return new Response(null, {status:302, headers: {Location: auth.toString(), 'Set-Cookie': cookieHeader('openscope_oauth_state', state, 600), 'Cache-Control':'no-store'}});
  }
  if (path === '/api/auth/callback' && request.method === 'GET') {
    if (!configured(env)) return error('Meta authorization is not configured on this server.', 503);
    const state = url.searchParams.get('state') || '', code = url.searchParams.get('code') || '';
    if (!/^[a-f0-9]{64}$/.test(state) || cookie(request, 'openscope_oauth_state') !== state)
      return error('Meta authorization state did not match this browser.', 400);
    const stateKey = 'state:' + await digest(state);
    if (!code || !await env.SESSION_KV.get(stateKey)) return error('Meta authorization was cancelled or expired.', 400);
    await env.SESSION_KV.delete(stateKey);
    let payload, linked;
    try {
      const exchange = new URL(`${GRAPH}/oauth/access_token`);
      for (const [k,v] of Object.entries({client_id: env.META_APP_ID, client_secret: env.META_APP_SECRET,
          redirect_uri: `${url.origin}/api/auth/callback`, code})) exchange.searchParams.set(k,v);
      const response = await fetch(exchange);
      if (!response.ok) throw new Error('exchange failed');
      payload = await response.json();
      if (!payload.access_token) throw new Error('missing token');
      const pages = await graph('me/accounts', payload.access_token, {fields:'instagram_business_account{id},access_token', limit:25});
      linked = (pages.data || []).find(p => p.instagram_business_account?.id && p.access_token);
    } catch { return error('Meta authorization could not be completed. Check app permissions and account linking.', 502); }
    if (!linked) return error('No linked Instagram Professional account was found for this authorization.', 403);
    const id = token();
    await env.SESSION_KV.put('session:' + await digest(id), JSON.stringify({
      igId: String(linked.instagram_business_account.id), pageToken: linked.access_token
    }), {expirationTtl: Math.max(60, Math.min(Number(payload.expires_in) || 3600, 3600))});
    return new Response(null, {status:303, headers: {Location:'/', 'Set-Cookie': cookieHeader('openscope_session', id, 3600), 'Cache-Control':'no-store'}});
  }
  if (path === '/api/auth/logout' && request.method === 'POST') {
    if (request.headers.get('Origin') !== url.origin) return error('Cross-origin logout is not accepted.', 403);
    const id = cookie(request, 'openscope_session');
    if (env.SESSION_KV && /^[a-f0-9]{64}$/.test(id)) await env.SESSION_KV.delete('session:' + await digest(id));
    return new Response(null, {status:303, headers: {Location:'/', 'Set-Cookie': cookieHeader('openscope_session', '', 0), 'Cache-Control':'no-store'}});
  }
  if (path.startsWith('/api/profile/') || path === '/api/account/analytics') {
    if (!rateLimit(request)) return error('Too many live requests. Try again shortly.', 429);
    if (!configured(env)) return error('Meta authorization is not configured on this server.', 503);
    const record = await session(request, env);
    if (!record) return error('Connect your Instagram Professional account first.', 401);
    try {
      if (path.startsWith('/api/profile/')) {
        const name = validUsername(decodeURIComponent(path.slice('/api/profile/'.length)));
        if (!name) return error('Enter a valid Instagram username.', 422);
        const fields = `business_discovery.username(${name}){username,name,biography,followers_count,media_count,profile_picture_url}`;
        const result = await graph(record.igId, record.pageToken, {fields});
        const found = result.business_discovery;
        if (!found?.username) return error('No eligible public Professional profile was returned by Meta.', 404);
        return json({kind:'public', source:'Meta Graph API Business Discovery', retrievedAt:now(),
          coverage:'Limited public metadata for an eligible Professional account. Verification, availability, private activity, and history are unavailable.',
          username:found.username, name:found.name ?? null, bio:found.biography ?? null,
          followers:found.followers_count ?? null, mediaCount:found.media_count ?? null,
          metrics:{posts:null,comments:null,likes:null,interactions:null,engagement:null},
          posts:[],comments:[],likes:[],hashtags:[],timeline:[]});
      }
      const profile = await graph(record.igId, record.pageToken, {fields:'username,name,biography,followers_count,media_count'});
      const media = await graph(`${record.igId}/media`, record.pageToken, {fields:'caption,timestamp,like_count,comments_count,media_type',limit:25});
      return json(analytics(profile, media));
    } catch (exc) { return error(exc.message || 'Meta data is unavailable.', 502); }
  }
  return error('API route not found.', 404);
}
export default {
  async fetch(request, env) {
    try {
      if (new URL(request.url).pathname.startsWith('/api/')) return await api(request, env);
      return env.ASSETS.fetch(request);
    } catch { return error('The live service is temporarily unavailable.', 503); }
  }
};
