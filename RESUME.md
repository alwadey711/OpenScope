# Resume OpenScope

Updated 2026-12-12. Read `AGENTS.md`, `PROJECT_STATE.md`, `TASKS.md`, `DECISIONS.md`, and `CHANGELOG.md`; check `git status --short --branch`.

- Local repo: `~/Projects/openscope`. Public repo: https://github.com/alwadey711/OpenScope.
- GitHub Pages (preserved static demo): https://alwadey711.github.io/OpenScope/.
- Cloudflare Worker (deployed full frontend and API): https://openscope-live.deathcountdd.workers.dev/.
- Worker KV namespace ID is in `wrangler.jsonc`; it is not a secret. Meta app ID `3079677632369845`, Business Login configuration `1184909830594692`, and exact HTTPS callback are configured. The Meta app secret is in a Cloudflare secret binding and local gitignored `.env` with mode 600; never print, commit, or send it.
- Public Worker `/`, `/api/health`, and `/api/provider/status` returned 200 with `configured: true`; no account was connected. Python urllib's default user agent gets Cloudflare 1010 on `workers.dev`; send a descriptive `User-Agent` or use a browser.
- Meta accepted OAuth settings and displayed the account-owner consent screen. **Stop here until the owner approves it in their Firefox browser.** The owner was asked via chat to open the Worker URL, click “Connect professional account,” authorize a linked Professional test account, and report when OpenScope returns. Do not approve consent on their behalf. No real Graph response has been validated.

After owner consent: check `/api/provider/status` in the authorized browser session, load `/api/account/analytics`, then query `/api/profile/<eligible-username>` once. Record only source, status, coverage, and nonpersonal counts. If Meta requests identity verification, business verification, or account linking, stop and ask the owner. Standard permissions currently work only for app roles; public access may require App Review.

Then verify demo/archive/report/RTL on the Worker once, update docs and screenshot if needed, and create/publish v0.3.0 only for verified capabilities. Keep GitHub Pages untouched. The local and remote Git histories differ; prior publication used GitHub Git Data API with a branch lease, so do not force-push. Do not repeat already passed synthetic tests unless code changes create a specific risk. No paid service was purchased or authorized.
