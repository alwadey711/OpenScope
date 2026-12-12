# OpenScope

**Public static demo:** https://alwadey711.github.io/OpenScope/ · **Source:** https://github.com/alwadey711/OpenScope

A browser-first Instagram analytics workspace for account owners (v0.3.0 candidate). Explore a clearly fictional demo, or analyze an Instagram data export that you request and provide yourself. Archive processing happens in your browser; the app does not send the ZIP to an analytics service.

> A username alone does not provide access to someone's private or complete activity history. OpenScope does not scrape profiles, bypass account controls, harvest contact details, or track other people.

## Features

- Optional authorized Meta connection for Professional account media analytics and limited Business Discovery public profile search. No Instagram password is entered into OpenScope.
- Fictional demo dashboard with an activity chart, hashtag summary, sample posts, and synthetic values clearly labeled.
- Import owner-provided Instagram ZIP exports in JSON format. The browser reads common media, comments, and likes JSON files without extracting to disk.
- Search captions and sort imported records.
- Export a standalone HTML report or JSON data.
- English and Arabic UI with RTL layout, dark theme, and responsive views.
- Local session only; imported data is held in browser memory and cleared by reloading or using “Clear imported data”.

Imported export coverage depends on the categories and date range selected in Instagram. The parser reports record counts found in JSON files; it does not infer missing likes, follower totals, verification, account availability, reach, or post-level engagement rate. Where values are unavailable, the UI displays an em dash. The fictional demo numbers are synthetic and must not be interpreted as real results.

## Run locally

Requires Python 3.10+ for the optional local FastAPI server.

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000>. Keep the server bound to loopback. The browser processes ZIP files locally; the FastAPI import endpoint is provided for local integration and is not configured for public exposure. There is no authentication on that endpoint.

Alternatively, serve `app/static/` with any static web server. The demo, browser ZIP import, record search, and report exports work without Python. Live profile search and authorized analytics require the configured backend and show an unavailable state on static hosting.

## Request your own export

In Instagram, use Accounts Center → Your information and permissions → Download your information. Choose JSON and include the activity categories you want to inspect. Once Instagram prepares the archive, select the ZIP in OpenScope. Menu wording may vary across Instagram versions.

No Instagram login or API key is needed for demo or archive analysis. The optional live provider uses Meta's Facebook Login for a linked Instagram Professional account. The user authorizes on Meta's page; OpenScope never asks for an Instagram password. A Meta app and approved permissions are required for visitors outside app roles. See [Meta's Instagram API collection](https://www.postman.com/meta/instagram/documentation/6yqw8pt/instagram-api) and [Insights documentation](https://developers.facebook.com/docs/insights/).

## Official live provider setup

1. Create a Meta app with Facebook Login and an Instagram Professional account linked to a Facebook Page. Configure the OAuth redirect URI in the Meta app.
2. Copy `.env.example` to `.env` locally and set `META_APP_ID`, `META_APP_SECRET`, and the exact `META_REDIRECT_URI`. Never put the secret in frontend JavaScript, Git, or GitHub Actions logs.
3. Start the FastAPI server and choose **Connect professional account**. Meta handles the login and returns authorization to the server. Tokens stay in server memory for at most one hour; server restarts require reconnection.
4. **My analytics** reads the latest 25 media items returned by Meta and computes sampled interactions/engagement. Username search uses Business Discovery and returns limited public metadata for eligible Professional accounts. Verification, availability, personal-account lookup, and third-party histories remain unavailable.

The flow is implemented and tested with synthetic provider responses. The Meta app accepted the deployed HTTPS callback and reached the owner consent screen, but no real Graph response or App Review approval has been verified yet. `META_REDIRECT_URI` must match the configured server origin and be HTTPS for public deployment.

## Deployment

The [public GitHub Pages site](https://alwadey711.github.io/OpenScope/) hosts the fictional demo and browser-side archive analysis at no server cost. GitHub Pages cannot execute OAuth or Graph API calls. The [public Cloudflare Worker](https://openscope-live.deathcountdd.workers.dev/) serves the same frontend and implements live API routes with short-lived OAuth state and session data in Workers KV. The Worker is deployed and its health and provider routes work. **Real account authorization and Graph data remain unverified pending owner consent.**

The Worker uses the free Workers and KV tiers within their limits. A paid Render blueprint remains available for the Python backend but is not required for the Worker path and has not been purchased. See [Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/), [KV pricing](https://developers.cloudflare.com/kv/platform/pricing/), and [GitHub Pages custom workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).

### Cloudflare Worker deployment

1. Sign in to Cloudflare on the intended account and run `npx wrangler login` locally.
2. Create a Workers KV namespace with `npx wrangler kv namespace create openscope-sessions`. Put its returned ID in `wrangler.jsonc` as the `SESSION_KV` namespace ID. The committed ID belongs to the OpenScope deployment; use your own ID for a fork.
3. Run `npx wrangler deploy`. It will publish the static frontend and the API at a `workers.dev` URL. Until the app secret is set, the API reports that Meta authorization is unavailable.
4. Set the app secret with `npx wrangler secret put META_APP_SECRET`. Never put it in `wrangler.jsonc`, frontend JavaScript, GitHub, or logs.
5. In Meta, register the exact `https://<worker-host>/api/auth/callback` Facebook Login redirect and complete any required app domain/website settings. The OpenScope Facebook Login for Business configuration ID is stored in `wrangler.jsonc` and selects `pages_show_list`, `pages_read_engagement`, `instagram_basic`, and `instagram_manage_insights` (required for Business Discovery). Public connections may require Meta App Review and business verification.
6. Check `/api/health`, `/api/provider/status`, real authorized OAuth, owner analytics, and eligible Business Discovery results. Record errors as unavailable; never substitute demo data for failed live requests.

### GitHub Pages setup

1. Push this repository to GitHub.
2. In **Settings → Pages**, set the build and deployment source to **GitHub Actions**.
3. The included `.github/workflows/pages.yml` publishes `app/static/` after pushes to `main`; use **Actions** to check deployment status.
4. Confirm the public demo loads, demo mode is visible, archive import works locally in the browser, and exports download.

Static deployment hosting is free within provider limits. Custom domains are optional and cost extra through the registrar. No server hosting cost is needed for the browser-only experience.

## Privacy and security

- The ZIP is read in memory in the browser and is not uploaded by the public static app.
- Browser ZIP reading checks file count and declared expanded size and ignores unsafe paths; do not use this app for archives from untrusted sources.
- No imported records are persisted by OpenScope. Closing/reloading clears in-memory data; downloads you explicitly export are saved by your browser.
- Set `ENABLE_LOCAL_IMPORT_API=0` for any public server. Its upload endpoint has no user authentication. Browser import needs no server upload.
- OAuth uses a short-lived state cookie. The Python server keeps tokens in process memory; the Worker stores them in Workers KV with a one-hour expiry. The app does not store Instagram passwords or access tokens in browser JavaScript. Live lookups require a connected, authorized Professional account.
- Do not commit Instagram exports, access tokens, or personal data.

## Development and validation

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m compileall -q app
node --check app/static/app.js
```

The parser currently recognizes common JSON structures but Instagram export schemas vary. See `TASKS.md` for validation and compatibility work still tracked.

## License and attribution

This project is distributed under GPL-3.0-only; see [LICENSE](LICENSE). It is inspired by [Osintgram](https://github.com/Datalux/Osintgram), which is separately authored and GPL-3.0-licensed. See [NOTICES.md](NOTICES.md) for source and dependency attribution.

## Screenshot

![OpenScope dashboard showing the fictional demo profile, metrics, chart, hashtag summary, and searchable posts](screenshots/openscope.png)
