# Project state

Updated: 2026-12-12 · OpenScope v0.3.0 in progress

## Working software

- Public GitHub Pages: https://alwadey711.github.io/OpenScope/ — fictional demo, browser-local owner ZIP import, searchable records, charts, HTML/JSON reports, dark/light themes, and Arabic RTL were verified earlier. The latest source deployment still returned HTTP 200.
- Public Cloudflare Worker: https://openscope-live.deathcountdd.workers.dev/ — serves the same frontend plus official Meta OAuth, limited Professional profile search, and sampled authorized owner media analytics. Workers KV stores short-lived OAuth state and one-hour server-side sessions. The Worker uses no paid service.
- Public repository: https://github.com/alwadey711/OpenScope. Upstream Osintgram attribution and GPL-3.0 notices remain in the repository.
- Meta app ID `3079677632369845`; Facebook Login for Business configuration ID `1184909830594692` selects `pages_show_list`, `pages_read_engagement`, `instagram_basic`, and `instagram_manage_insights`. The exact Worker callback was saved in Meta settings: `https://openscope-live.deathcountdd.workers.dev/api/auth/callback`.
- Meta secret is in a Cloudflare Worker secret binding and in local gitignored `.env` (file mode 600). No secret, token, cookie, or owner export is committed.

## Validation completed

- Wrangler deployed the Worker and eight static assets. Public `/`, `/api/health`, and `/api/provider/status` returned HTTP 200; provider status was `configured: true, connected: false` before owner consent. Python's default urllib user agent triggered Cloudflare error 1010 on `workers.dev`; a descriptive user agent and browser requests worked, as Cloudflare documents.
- Meta accepted the callback and opened its official account-owner consent screen. The browser stopped there. **No real access token or Graph data has been obtained or validated.** No synthetic result was shown as live data.
- Before deployment, three Worker boundary tests and six focused Python provider tests passed. A local Wrangler run verified the saved `config_id`, Secure HttpOnly SameSite=Lax state cookie, and rejected invalid callbacks. No further tests were repeated in the latest deployment turn.
- GitHub Pages remained separate and working. No paid service was purchased.

## Owner action and remaining work

- The account owner must approve the official Meta consent screen in their own Firefox browser using a linked Instagram Professional test account. The request was sent through the chat UI. Stop if Meta requires further identity verification, business verification, or account linking.
- After consent, check the connected status, load authorized owner analytics, and perform one Business Discovery lookup for an eligible profile. Record real API responses and limits without exposing personal values.
- Confirm whether Meta Basic app domain/website fields are required for publication; the exact OAuth callback already worked through the consent screen. Standard permission access currently applies only to app roles; public access may require Meta App Review and a verified business portfolio.
- Finish integrated browser validation and publish a v0.3.0 tag/release only after the supported live behavior is verified. Do not claim public live access for all visitors before Meta grants advanced access.
