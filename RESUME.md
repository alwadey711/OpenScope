# Resume OpenScope

Updated 2026-12-12 during v0.3.0. Read `AGENTS.md`, `PROJECT_STATE.md`, `TASKS.md`, `DECISIONS.md`, and `CHANGELOG.md`; check `git status --short --branch` before editing.

## Confirmed working

- Public repository: https://github.com/alwadey711/OpenScope
- GitHub Pages: https://alwadey711.github.io/OpenScope/ — preserve this static deployment. Demo, browser-local owner ZIP import, JSON export, Arabic RTL, and policy pages were verified. Pages has no live API.
- Local project: `~/Projects/openscope`. Python backend and static frontend remain available for local development.

## Current milestone

- `worker/index.js` and `wrangler.jsonc` implement a Cloudflare Workers live backend with KV-backed OAuth states and short-lived server-side sessions. The Worker serves `app/static` as assets. Wrangler dry-run succeeded; three focused Worker tests and ten Python provider/import tests passed. **The Worker is not deployed, and real Meta calls are not validated.** `wrangler.jsonc` still has a placeholder KV namespace ID.
- `worker/index.js` and `wrangler.jsonc` implement a Cloudflare Workers live backend with KV-backed OAuth states and short-lived server-side sessions. The Worker serves `app/static` as assets. Wrangler dry-run succeeded; three focused Worker tests and ten Python provider/import tests passed. A local Wrangler server returned HTTP 200 for `/` and `/api/health`; live routes correctly remained unavailable without a secret. **The Worker is not deployed, and real Meta calls are not validated.** `wrangler.jsonc` still has a placeholder KV namespace ID.
- Meta app ID `3079677632369845`, settings at https://developers.facebook.com/apps/3079677632369845/settings/basic/. Privacy, terms, and deletion URLs were saved and confirmed in the dashboard. The app is unpublished. Its Facebook Login route is supported but legacy and requires a linked Page and Instagram Professional account for the implemented Business Discovery flow.
- Meta app ID `3079677632369845`, settings at https://developers.facebook.com/apps/3079677632369845/settings/basic/. Privacy, terms, and deletion URLs were saved. The four required permissions are ready for testing, and Facebook Login for Business configuration `1184909830594692` selects them with a user token. OAuth uses its `config_id`. The app is unpublished and not associated with a business portfolio, so standard access is limited to app roles. A linked Page and Instagram Professional account are needed for the implemented Business Discovery flow.
- A local Wrangler run with a synthetic secret verified `/api/auth/start` redirects to Meta using the saved `config_id`, sends no secret, and sets a Secure HttpOnly SameSite=Lax state cookie; an invalid callback returned HTTP 400. No real Meta token exchange occurred. GitHub Pages remained HTTP 200 after the latest source publication.
- Cloudflare GitHub OAuth consent was granted, but Cloudflare rejected sign-in because the account uses a different login provider. The owner was asked to sign in to Cloudflare in the existing Firefox browser. Meta asked for Facebook password re-entry to show the app secret; the owner was asked to save `META_APP_SECRET=...` in gitignored `.env`. Do not ask the owner to send passwords or secrets in chat.

## Next actions

1. Once Cloudflare sign-in is available, create a free Workers KV namespace, set its ID in `wrangler.jsonc`, and deploy `openscope-live` with Wrangler. Keep GitHub Pages running. Set `META_APP_SECRET` with `wrangler secret put` from local `.env` without printing it; do not commit `.env`.
2. Record the actual Workers HTTPS URL. In Meta Basic settings, add its app domain and website platform. Configure the exact `https://.../api/auth/callback` redirect in Facebook Login for Business settings (`/business-login/settings`). Request `pages_show_list`, `pages_read_engagement`, `instagram_basic`, and `instagram_manage_insights` for Business Discovery. Do not add publishing/message permissions.
3. Use an authorized linked Instagram Professional test account to complete OAuth, load owner media analytics, and search an eligible public Professional profile. Record exact successes and API limitations. If Meta requires identity/business verification or the owner lacks a linked account, ask for that intervention and continue independent documentation.
4. Verify the deployed Worker homepage, `/api/health`, provider status, demo, local ZIP import, reports, and RTL. Update README, source/coverage wording, recovery files, and screenshots if UI changes. Commit and publish, create v0.3.0 tag/release only for actually verified capabilities.

Focused checks: `node --test tests/worker.test.mjs`, `python -m pytest -q tests/test_meta_provider.py tests/test_import.py`, `node --check worker/index.js`, `npx wrangler deploy --dry-run`. Previous remote publication used GitHub Git Data API with a branch lease because local/remote Git histories differ; never force-push blindly. Never commit tokens, cookies, `.env`, or account exports.
