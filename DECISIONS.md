# Architecture decisions

- Preserve the static frontend and browser-local owner archive processing. The demo and reports remain usable without backend credentials.
- Use Meta Graph API with Facebook Login for authorized Instagram Professional accounts. Business Discovery provides limited public metadata only after authorization; owner analytics uses recent media returned by Meta. No password, scraping, or private-account access is added.
- Keep Meta app secret and page token server-side. OAuth state is tied to a short-lived HttpOnly browser cookie; the Python development server keeps sessions in memory, while the public Worker uses Workers KV with one-hour expiry.
- Display live, imported, unavailable, and fictional values with distinct source and coverage labels. Imported likes are not repurposed as received engagement.
- Keep GitHub Pages for the free static demo and use a free Cloudflare Worker with KV for the live API. A Render Starter blueprint remains as an optional paid Python host but was not purchased or deployed.
- Disable the unauthenticated server ZIP upload route on any public host; browser import works locally in the visitor's browser.
- Add a Cloudflare Worker adapter for the public live deployment. It serves the existing static frontend as assets and stores short-lived OAuth states and server-side Meta sessions in Workers KV. The Python backend remains available for local development. GitHub Pages continues serving the credential-free demo.
- Request `pages_show_list`, `pages_read_engagement`, and `instagram_basic` for Page linking and sampled media. Also request `instagram_manage_insights` because Meta's permission catalog says it enables discovery and reading of other eligible business profiles; the app does not call the Insights edge.
- Use the saved Meta Facebook Login for Business configuration ID in the OAuth dialog when available. It selects the four permissions enabled in the Meta dashboard and a user access token. Fall back to explicit scopes only for other authorized app setups. The configuration's standard access is limited to app roles until Meta grants advanced access.
- Preserve upstream Osintgram attribution and GPL-3.0-only licensing. No upstream implementation source files are copied.
