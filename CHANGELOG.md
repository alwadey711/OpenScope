# Changelog

## 0.3.0 — in progress
- Added a Cloudflare Worker adapter for live Meta OAuth and authorized analytics with KV session storage. It has passed local tests and a deployment dry-run; public deployment is pending account access.
- Scoped OAuth to the Page, basic profile/media, and Business Discovery permissions used by the app.
- Configured public policy URLs in the Meta app.
- Enabled the four required Meta permissions and created a user-token Facebook Login for Business configuration; OAuth now uses its configuration ID.
- Verified the configured OAuth start URL and state-cookie protections in a local Wrangler runtime.
- Verified local Worker routing and documented its free deployment steps.
- Renamed the application and repository directory to OpenScope.
- Added and verified public privacy, terms, and data deletion pages for Meta configuration.
- Published the source and verified the static GitHub Pages demo, archive import, report export, and RTL at `https://alwadey711.github.io/OpenScope/`. Meta configuration and live backend deployment remain in progress.

## 0.2.0 — 2026-12-12
- Added authorized Meta Professional account connection through Facebook Login.
- Added eligible public Professional profile search through Business Discovery.
- Added authorized owner media analytics, with sampled interactions, engagement, captions, hashtags, and activity timeline.
- Added explicit live/unavailable states and source coverage, server-side token handling, provider tests, and a Render deployment blueprint.
- Preserved the v0.1.0 archive, demo, reporting, RTL, and theme features.

## 0.1.0 — 2026-12-12
- Added fictional demo dashboard and browser-local owner archive analysis.
- Added searchable records, reports, documentation, licensing, and a GitHub Pages workflow.
