from __future__ import annotations

import json
import os
import re
import secrets
import time
import zipfile
from collections import Counter, defaultdict, deque
from datetime import datetime, timezone
from io import BytesIO
from pathlib import PurePosixPath

import httpx
from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from . import meta_provider

app = FastAPI(title="OpenScope", docs_url=None, redoc_url=None)
MAX_UPLOAD = 50 * 1024 * 1024
_oauth_states: dict[str, float] = {}
_sessions: dict[str, tuple[str, str, float]] = {}
_rate: dict[str, deque] = defaultdict(deque)


def _limited(request: Request):
    key = request.client.host if request.client else "unknown"
    now = time.monotonic()
    attempts = _rate[key]
    while attempts and now - attempts[0] > 60:
        attempts.popleft()
    if len(attempts) >= 20:
        raise HTTPException(429, "Too many live requests. Try again shortly.")
    attempts.append(now)


def _session(request: Request) -> tuple[str, str]:
    token = request.cookies.get("openscope_session")
    record = _sessions.get(token or "")
    if not record or record[2] < time.time():
        raise HTTPException(401, "Connect your Instagram Professional account first.")
    return record[0], record[1]


def _meta_config() -> tuple[str, str, str]:
    values = (os.getenv("META_APP_ID", ""), os.getenv("META_APP_SECRET", ""), os.getenv("META_REDIRECT_URI", ""))
    if not all(values):
        raise HTTPException(503, "Meta authorization is not configured on this server.")
    return values


def walk_values(node):
    stack = [node]
    visited = 0
    while stack and visited < 200_000:
        current = stack.pop()
        visited += 1
        if isinstance(current, dict):
            yield current
            stack.extend(current.values())
        elif isinstance(current, list):
            stack.extend(current)


def text_value(value):
    if isinstance(value, dict):
        if value.get("value") or value.get("title"):
            return value.get("value") or value.get("title") or ""
        rows = value.get("string_list_data")
        if isinstance(rows, list):
            for row in rows:
                if isinstance(row, dict) and row.get("value"):
                    return row["value"]
        return ""
    return str(value or "")


def parse_archive(raw: bytes):
    posts, comments, likes, dates, captions, hashtags = [], [], [], [], [], Counter()
    files_seen = 0
    try:
        archive = zipfile.ZipFile(BytesIO(raw))
    except zipfile.BadZipFile as exc:
        raise HTTPException(400, "That file is not a readable ZIP archive.") from exc
    with archive:
        entries = [i for i in archive.infolist() if not i.is_dir()]
        if len(entries) > 5000 or sum(i.file_size for i in entries) > 250 * 1024 * 1024:
            raise HTTPException(413, "The expanded archive is too large to process safely.")
        for item in entries:
            path = PurePosixPath(item.filename)
            if path.is_absolute() or ".." in path.parts or item.file_size > 20 * 1024 * 1024:
                continue
            if not path.name.lower().endswith(".json"):
                continue
            try:
                data = json.loads(archive.read(item))
            except (ValueError, UnicodeDecodeError, RuntimeError, zipfile.BadZipFile):
                continue
            files_seen += 1
            name = path.name.lower()
            all_nodes = list(walk_values(data))
            if "media" in name or ("post" in name and "comment" not in name and "like" not in name):
                for obj in all_nodes:
                    caption = text_value(obj.get("title") or obj.get("caption"))
                    if caption and len(caption) > 4:
                        stamp = obj.get("creation_timestamp") or obj.get("timestamp")
                        try:
                            date = datetime.fromtimestamp(int(stamp), timezone.utc).date().isoformat() if stamp else ""
                        except (ValueError, TypeError, OSError):
                            date = ""
                        posts.append({"date": date, "caption": caption[:1200], "likes": None, "comments": None})
                        captions.append(caption)
                        if date: dates.append(date)
                        hashtags.update(re.findall(r"(?<!\w)#[\w\u0600-\u06ff]+", caption.lower()))
            if "comment" in name:
                for obj in all_nodes:
                    if not any(key in obj for key in ("string_list_data", "comment", "title")):
                        continue
                    comment = text_value(obj.get("comment") or obj.get("title") or obj)
                    if comment:
                        stamp = obj.get("creation_timestamp") or obj.get("timestamp")
                        try: date = datetime.fromtimestamp(int(stamp), timezone.utc).date().isoformat() if stamp else ""
                        except (ValueError, TypeError, OSError): date = ""
                        comments.append({"date": date, "text": comment[:1000]})
                        if date: dates.append(date)
            if "like" in name:
                for obj in all_nodes:
                    title = text_value(obj.get("title"))
                    if title: likes.append({"date": "", "text": title[:300]})
    if not files_seen:
        raise HTTPException(400, "No readable JSON files were found in this archive.")
    return {
        "source": "Instagram account export supplied by the account owner",
        "retrievedAt": datetime.now(timezone.utc).isoformat(),
        "coverage": "Only records found in the supplied export are included. Instagram exports vary by selection and date range.",
        "metrics": {"posts": len(posts), "comments": len(comments), "likes": len(likes), "interactions": None, "followers": None, "engagement": None},
        "posts": posts[:10000], "comments": comments[:10000], "likes": likes[:10000],
        "hashtags": [{"tag": k, "count": v} for k, v in hashtags.most_common(12)],
        "timeline": [{"date": k, "count": v} for k, v in sorted(Counter(dates).items())],
        "filesScanned": files_seen,
    }


@app.get("/api/health")
def health(): return {"ok": True}


@app.post("/api/import")
async def import_archive(request: Request, file: UploadFile = File(...)):
    if os.getenv("ENABLE_LOCAL_IMPORT_API", "1") == "0":
        raise HTTPException(404, "Server upload is disabled. Use browser import.")
    origin = request.headers.get("origin")
    if origin and origin.rstrip("/") != str(request.base_url).rstrip("/"):
        raise HTTPException(403, "Cross-origin import requests are not accepted.")
    if not file.filename or not file.filename.lower().endswith(".zip"):
        raise HTTPException(400, "Choose the ZIP file downloaded from Instagram.")
    raw = await file.read(MAX_UPLOAD + 1)
    if len(raw) > MAX_UPLOAD:
        raise HTTPException(413, "Archive must be 50 MB or smaller.")
    return parse_archive(raw)


@app.get("/api/provider/status")
def provider_status(request: Request):
    configured = all(os.getenv(k) for k in ("META_APP_ID", "META_APP_SECRET", "META_REDIRECT_URI"))
    record = _sessions.get(request.cookies.get("openscope_session", ""))
    return {"configured": bool(configured), "connected": bool(record and record[2] > time.time()),
            "provider": "Meta Graph API · Professional accounts"}


@app.get("/api/auth/start")
def auth_start(request: Request):
    _limited(request)
    app_id, _, redirect_uri = _meta_config()
    for old, expiry in list(_oauth_states.items()):
        if expiry < time.time():
            _oauth_states.pop(old, None)
    state = secrets.token_urlsafe(32)
    _oauth_states[state] = time.time() + 600
    from urllib.parse import urlencode
    params = {"client_id": app_id, "redirect_uri": redirect_uri, "response_type": "code", "state": state}
    config_id = os.getenv("META_LOGIN_CONFIG_ID", "")
    if config_id:
        params["config_id"] = config_id
    else:
        params["scope"] = "pages_show_list,pages_read_engagement,instagram_basic,instagram_manage_insights"
    response = RedirectResponse(f"https://www.facebook.com/{meta_provider.GRAPH_VERSION}/dialog/oauth?{urlencode(params)}")
    response.set_cookie("openscope_oauth_state", state, httponly=True,
                        secure=redirect_uri.startswith("https://"), samesite="lax", max_age=600)
    return response


@app.get("/api/auth/callback")
async def auth_callback(request: Request, code: str = "", state: str = ""):
    if not state or request.cookies.get("openscope_oauth_state") != state:
        raise HTTPException(400, "Meta authorization state did not match this browser.")
    deadline = _oauth_states.pop(state, 0)
    if not code or deadline < time.time():
        raise HTTPException(400, "Meta authorization was cancelled or expired. Please reconnect.")
    app_id, app_secret, redirect_uri = _meta_config()
    try:
        async with httpx.AsyncClient(timeout=12.0) as client:
            result = await client.get(f"{meta_provider.GRAPH_ROOT}/oauth/access_token", params={
                "client_id": app_id, "client_secret": app_secret, "redirect_uri": redirect_uri, "code": code})
            result.raise_for_status()
            payload = result.json()
        user_token = payload["access_token"]
        ig_user_id, page_token = await meta_provider.linked_account(user_token)
    except (httpx.HTTPError, ValueError, KeyError, meta_provider.ProviderError) as exc:
        raise HTTPException(502, "Meta authorization could not be completed. Check app permissions and account linking.") from exc
    session_id = secrets.token_urlsafe(32)
    _sessions[session_id] = (ig_user_id, page_token, time.time() + min(int(payload.get("expires_in", 3600)), 3600))
    response = RedirectResponse("/", status_code=303)
    response.set_cookie("openscope_session", session_id, httponly=True, secure=redirect_uri.startswith("https://"),
                        samesite="lax", max_age=3600)
    response.delete_cookie("openscope_oauth_state")
    return response


@app.post("/api/auth/logout")
def auth_logout(request: Request):
    token = request.cookies.get("openscope_session", "")
    _sessions.pop(token, None)
    response = RedirectResponse("/", status_code=303)
    response.delete_cookie("openscope_session")
    return response


@app.get("/api/profile/{username}")
async def profile_lookup(username: str, request: Request):
    _limited(request)
    _meta_config()
    ig_user_id, token = _session(request)
    try:
        return await meta_provider.public_profile(ig_user_id, token, username)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    except meta_provider.ProviderError as exc:
        raise HTTPException(404, str(exc)) from exc


@app.get("/api/account/analytics")
async def account_analytics(request: Request):
    _limited(request)
    _meta_config()
    ig_user_id, token = _session(request)
    try:
        return await meta_provider.owner_analytics(ig_user_id, token)
    except meta_provider.ProviderError as exc:
        raise HTTPException(502, str(exc)) from exc


app.mount("/", StaticFiles(directory="app/static", html=True), name="static")
