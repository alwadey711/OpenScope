# Architecture decisions

- Preserve the static frontend and browser-local owner archive processing. The demo and reports remain usable without backend credentials.
- Use Meta Graph API with Facebook Login for authorized Instagram Professional accounts. Business Discovery provides limited public metadata only after authorization; owner analytics uses recent media returned by Meta. No password, scraping, or private-account access is added.
- Keep Meta app secret and page token server-side. OAuth state is tied to a short-lived HttpOnly browser cookie; account session remains in memory for up to one hour. One backend instance is assumed.
- Display live, imported, unavailable, and fictional values with distinct source and coverage labels. Imported likes are not repurposed as received engagement.
- Use GitHub Pages or Cloudflare Pages for the free static demo. For the current Python OAuth backend, prepare a Render Starter blueprint ($7/month as of 2026-12-12). Render Free sleeps and loses in-memory sessions. Cloudflare Python Workers support FastAPI, but this app needs durable session state and compatibility validation before a Worker deployment.
- Disable the unauthenticated server ZIP upload route on any public host; browser import works locally in the visitor's browser.
- Add a Cloudflare Worker adapter for the public live deployment. It serves the existing static frontend as assets and stores short-lived OAuth states and server-side Meta sessions in Workers KV. The Python backend remains available for local development. GitHub Pages continues serving the credential-free demo.
- Request `pages_show_list`, `pages_read_engagement`, and `instagram_basic` for Page linking and sampled media. Also request `instagram_manage_insights` because Meta's permission catalog says it enables discovery and reading of other eligible business profiles; the app does not call the Insights edge.
- Use the saved Meta Facebook Login for Business configuration ID in the OAuth dialog when available. It selects the four permissions enabled in the Meta dashboard and a user access token. Fall back to explicit scopes only for other authorized app setups. The configuration's standard access is limited to app roles until Meta grants advanced access.
- Preserve upstream Osintgram attribution and GPL-3.0-only licensing. No upstream implementation source files are copied.
