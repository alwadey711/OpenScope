# Project state

Updated: 2026-12-12 · v0.3.0 OpenScope rebrand underway

## Implemented

- Existing v0.1.0 browser-local ZIP import, fictional demo, searchable posts/comments/likes, chart, Arabic RTL, themes, and JSON/HTML reports preserved.
- Username search UI now calls a Meta Business Discovery adapter. It requires a connected, authorized Instagram Professional account; eligible public Professional profiles return limited metadata. No fallback synthetic results are presented on errors.
- Meta Facebook Login OAuth flow implemented with random state, matching browser cookie, server-side token exchange, short-lived in-memory session, HttpOnly cookie, and disconnect endpoint. Live authorization is not yet validated. App never receives an Instagram password.
- Authorized owner media analytics reads the latest 25 media returned by Meta and computes sample interactions, hashtags, timeline, and an explicitly scoped engagement rate. It does not call the Instagram Insights edge or claim full history.
- Live/imported/demo/unavailable source labels and coverage are displayed. The Meta app exists, but live requests have not yet been validated.
- GitHub Pages static workflow retained. `render.yaml` prepares a paid single-instance Python backend for the complete live app with server upload disabled. The public GitHub Pages demo is deployed; the live backend is not.

## Validation

- Ten synthetic tests passed, covering archive import, Meta mapping, username validation, unconfigured provider, and OAuth start URL/state.
- Python compilation, JavaScript syntax, GitHub Actions YAML, and Render YAML parsed.
- Chromium smoke checked unconfigured search state, demo preservation, mobile viewport, and Arabic search label with no page errors.
- Current screenshot: `screenshots/openscope.png`.

## Limits and blockers

- Meta app secret, exact redirect URI, approved permissions, and an authorized Professional account are required to validate live authorization and data. No live call has been made.
- Business Discovery does not provide universal username lookup, verification status, or third-party activity history. Personal/private accounts remain unsupported.
- Server sessions live in process memory and last at most one hour; restarts require reconnection. This implementation targets one backend instance. Cloudflare Workers would need durable session state.
- The owner authorized public repository creation and deployment. Existing empty public repository `alwadey711/InstaScope` was renamed to `alwadey711/OpenScope` via authenticated browser. Source is published at `https://github.com/alwadey711/OpenScope`; GitHub Pages is live at `https://alwadey711.github.io/OpenScope/`. The workflow run `48972072857` succeeded on retry after enabling GitHub Actions as Pages source.
- Render Starter is currently listed at $7/month; its live deployment has not been tested. GitHub Pages/Cloudflare Pages can serve only the static mode without the backend.

## Meta dashboard finding

- Authenticated browser confirms the OpenScope Meta developer app exists (app ID `3079677632369845`). Its Instagram use case uses Unified Login setup and reports that a business portfolio selection is mandatory. This has not yet been completed.
- Existing FastAPI provider uses Facebook Login permissions; the actual app use-case configuration must be reconciled before claiming live API validation.

## Public deployment check

- Pages index, JavaScript, CSS, and JSZip assets returned HTTP 200. Chromium verified the deployed fictional demo, synthetic ZIP import, JSON export, and Arabic RTL. The static Pages deployment does not host the Meta OAuth backend; live Meta features remain unavailable there.

- Added public privacy, terms, and data deletion pages for Meta app configuration. Cloudflare Workers was identified as a free backend option; account sign-in requires GitHub consent.

- Final public check: Pages workflow `48973272538` succeeded; homepage, privacy, terms, and deletion pages returned HTTP 200 on 2026-12-12. User requested pause before remaining live integration.

## Current v0.3.0 work

- Owner authorized Cloudflare GitHub sign-in. GitHub consent succeeded, but Cloudflare reported that the existing account uses a different login provider. Owner sign-in through that provider is pending.
- Added `worker/index.js` and `wrangler.jsonc` for a free Workers deployment with KV-backed OAuth states and one-hour server-side sessions. The existing static frontend is served as assets; GitHub Pages stays intact. Worker auth/data boundaries passed three focused tests, the Python provider/import tests passed (10), and Wrangler dry-run packaged eight assets. Cloudflare deployment and real API responses remain unvalidated.
- Meta app secret reveal requires Facebook password re-entry. Owner was asked to put the app secret in gitignored `.env`, without sharing it in chat.
- Saved the public privacy, terms, and deletion URLs in Meta Basic settings; dashboard showed “Changes saved.”
- Local Wrangler server returned HTTP 200 for the frontend and `/api/health`; provider status reported unconfigured and live search returned HTTP 503 as expected without a secret. The local server was stopped after the check.
- Meta dashboard now marks `instagram_basic`, `instagram_manage_insights`, `pages_read_engagement`, and `pages_show_list` ready for testing. `instagram_manage_insights` is needed for Business Discovery per Meta's own permission description. Created the “OpenScope read analytics” Facebook Login for Business configuration (`1184909830594692`) with only those four permissions and a user access token. The app is not associated with a business portfolio, so standard permission access is limited to app roles. OAuth now sends its `config_id` when configured. Six focused Python provider tests and three Worker tests passed after this change.
- A local Wrangler run with a synthetic secret returned HTTP 302 from `/api/auth/start`; its Meta URL contained the saved `config_id`, omitted the secret and separate scope list, and set a Secure HttpOnly SameSite=Lax state cookie. An invalid callback returned HTTP 400. No real Meta exchange occurred. The GitHub Pages workflow for remote commit `fd8244b` succeeded and the site returned HTTP 200.
