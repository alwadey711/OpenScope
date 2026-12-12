# Resume instructions

1. Read `AGENTS.md`, `PROJECT_STATE.md`, `TASKS.md`, `DECISIONS.md`, and `CHANGELOG.md` in `~/Projects/openscope`.
2. Check `git status --short --branch` and release tags before editing. Continue pending tasks in `TASKS.md`.
3. Local app: `pip install -r requirements.txt && uvicorn app.main:app --host 127.0.0.1 --port 8000`. Static demo/archive mode needs no backend.
4. Optional Meta provider: copy `.env.example` to `.env`, set app ID/secret/redirect URI locally, and configure the exact OAuth redirect in the Meta app. Never commit `.env` or tokens.
5. Focused checks: `python -m pytest -q tests/test_meta_provider.py tests/test_import.py`, `node --check app/static/app.js`, `python -m compileall -q app`.
6. Pages workflow publishes `app/static` but contains no live backend. `render.yaml` prepares a single-instance Python host and disables server uploads. Neither is publicly deployed yet.
7. Do not fabricate live results, add username scraping, request Instagram passwords, or expose tokens. Public repository creation and deployment are authorized in the current session; paid purchases require approval. Record real Meta/API and deployment validation separately from synthetic tests.
