"""Official Meta Graph API adapter for authorized Professional accounts."""
from __future__ import annotations
import re
from collections import Counter
from datetime import datetime, timezone
import httpx

GRAPH_VERSION = "v27.0"
GRAPH_ROOT = f"https://graph.facebook.com/{GRAPH_VERSION}"
USERNAME = re.compile(r"^[A-Za-z0-9._]{1,30}$")

class ProviderError(Exception):
    pass

def valid_username(username: str) -> str:
    name = username.lstrip("@")
    if not USERNAME.fullmatch(name):
        raise ValueError("Enter a valid Instagram username (letters, numbers, periods, underscores).")
    return name

async def graph_get(path: str, token: str, **params) -> dict:
    try:
        async with httpx.AsyncClient(timeout=12.0) as client:
            response = await client.get(f"{GRAPH_ROOT}/{path}", params=params,
                                        headers={"Authorization": f"Bearer {token}"})
            response.raise_for_status()
            payload = response.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise ProviderError("Meta could not return this data. Check account permissions and try again.") from exc
    if "error" in payload:
        raise ProviderError("Meta did not grant access to this data.")
    return payload

async def linked_account(user_token: str) -> tuple[str, str]:
    pages = await graph_get("me/accounts", user_token, fields="instagram_business_account{id},access_token", limit=25)
    for page in pages.get("data", []):
        ig = (page.get("instagram_business_account") or {}).get("id")
        token = page.get("access_token")
        if ig and token:
            return str(ig), token
    raise ProviderError("No linked Instagram Professional account was found for this authorization.")

async def public_profile(ig_user_id: str, token: str, username: str) -> dict:
    username = valid_username(username)
    fields = f"business_discovery.username({username}){{username,name,biography,followers_count,media_count,profile_picture_url}}"
    payload = await graph_get(ig_user_id, token, fields=fields)
    found = payload.get("business_discovery")
    if not isinstance(found, dict) or not found.get("username"):
        raise ProviderError("No eligible public Professional profile was returned by Meta.")
    return {
        "kind": "public", "source": "Meta Graph API Business Discovery",
        "retrievedAt": datetime.now(timezone.utc).isoformat(),
        "coverage": "Limited public metadata for an eligible Professional account. Verification, availability, private activity, and history are unavailable.",
        "username": found["username"], "name": found.get("name"), "bio": found.get("biography"),
        "followers": found.get("followers_count"), "mediaCount": found.get("media_count"),
        "metrics": {"posts": None, "comments": None, "likes": None, "interactions": None, "engagement": None},
        "posts": [], "comments": [], "likes": [], "hashtags": [], "timeline": [],
    }

async def owner_analytics(ig_user_id: str, token: str) -> dict:
    profile = await graph_get(ig_user_id, token, fields="username,name,biography,followers_count,media_count")
    media = await graph_get(f"{ig_user_id}/media", token, fields="caption,timestamp,like_count,comments_count,media_type", limit=25)
    posts, hashtags, timeline = [], Counter(), Counter()
    for item in media.get("data", []):
        caption = str(item.get("caption") or "")[:1200]
        date = str(item.get("timestamp") or "")[:10]
        likes, comments = item.get("like_count"), item.get("comments_count")
        posts.append({"date": date, "caption": caption, "likes": likes, "comments": comments})
        hashtags.update(tag.lower() for tag in re.findall(r"(?<!\w)#[\w\u0600-\u06ff]+", caption))
        if date: timeline[date] += (likes or 0) + (comments or 0)
    interactions = sum((p["likes"] or 0) + (p["comments"] or 0) for p in posts)
    followers = profile.get("followers_count")
    engagement = round(interactions / len(posts) / followers * 100, 2) if followers and posts else None
    return {
        "kind": "live", "source": "Meta Graph API · authorized Instagram Professional account",
        "retrievedAt": datetime.now(timezone.utc).isoformat(),
        "coverage": f"Latest {len(posts)} media returned by Meta (up to 25); metrics use available like/comment counts. Engagement uses current follower count and sampled posts.",
        "username": profile.get("username"), "name": profile.get("name"), "bio": profile.get("biography"),
        "followers": followers, "mediaCount": profile.get("media_count"),
        "metrics": {"posts": len(posts), "comments": None, "likes": None, "interactions": interactions, "engagement": engagement},
        "posts": posts, "comments": [], "likes": [],
        "hashtags": [{"tag": tag, "count": count} for tag, count in hashtags.most_common(12)],
        "timeline": [{"date": date, "count": count} for date, count in sorted(timeline.items())],
    }
