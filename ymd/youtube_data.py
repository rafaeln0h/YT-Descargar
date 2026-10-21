"""Optional public metadata from the official YouTube Data API v3."""

from __future__ import annotations

import os
import re
from typing import Any

import requests

BASE_URL = "https://www.googleapis.com/youtube/v3"
VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")
CHANNEL_ID = re.compile(r"^UC[A-Za-z0-9_-]{22}$")
PLAYLIST_ID = re.compile(r"^[A-Za-z0-9_-]{10,128}$")


def public_details(kind: str, identifier: str, *, key: str | None = None, session: Any = requests) -> dict[str, Any]:
    """Fetch one public resource; never include the key or signed URLs in output."""
    api_key = key if key is not None else os.environ.get("YOUTUBE_DATA_API_KEY", "")
    if not api_key:
        return {"status": "disabled", "item": None}
    if kind == "video" and VIDEO_ID.fullmatch(identifier):
        resource, parts = "videos", "snippet,contentDetails,statistics"
    elif kind == "channel" and CHANNEL_ID.fullmatch(identifier):
        resource, parts = "channels", "snippet,contentDetails,statistics"
    else:
        raise ValueError("Identificador de YouTube no válido")
    try:
        response = session.get(
            f"{BASE_URL}/{resource}",
            params={"part": parts, "id": identifier, "key": api_key},
            timeout=8,
        )
        response.raise_for_status()
        rows = response.json().get("items") or []
        if not rows:
            return {"status": "not_found", "item": None}
        row = rows[0]
        snippet = row.get("snippet") or {}
        stats = row.get("statistics") or {}
        details = row.get("contentDetails") or {}
        item = {
            "id": identifier,
            "type": kind,
            "title": str(snippet.get("title") or ""),
            "description": str(snippet.get("description") or ""),
            "published_at": str(snippet.get("publishedAt") or ""),
            "channel_id": str(snippet.get("channelId") or (identifier if kind == "channel" else "")),
            "views": stats.get("viewCount"),
            "source": "youtube_data_api_v3",
        }
        if kind == "video":
            item["duration_iso8601"] = str(details.get("duration") or "")
        else:
            item["uploads_playlist_id"] = str((details.get("relatedPlaylists") or {}).get("uploads") or "")
        return {"status": "ok", "item": item}
    except (requests.RequestException, ValueError, TypeError):
        return {"status": "error", "item": None}


def public_playlist_items(
    playlist_id: str,
    *,
    limit: int = 2000,
    key: str | None = None,
    session: Any = requests,
) -> dict[str, Any]:
    """Read a public playlist when local extraction is unavailable."""
    if not PLAYLIST_ID.fullmatch(playlist_id or ""):
        raise ValueError("ID de playlist no válido")
    api_key = key if key is not None else os.environ.get("YOUTUBE_DATA_API_KEY", "")
    if not api_key:
        return {"status": "disabled", "items": []}
    max_items = max(1, min(int(limit), 5000))
    items: list[dict[str, Any]] = []
    token = ""
    seen_tokens: set[str] = set()
    try:
        while len(items) < max_items:
            params = {"part": "snippet,contentDetails", "playlistId": playlist_id, "maxResults": min(50, max_items - len(items)), "key": api_key}
            if token:
                params["pageToken"] = token
            response = session.get(f"{BASE_URL}/playlistItems", params=params, timeout=10)
            response.raise_for_status()
            body = response.json()
            for row in body.get("items") or []:
                snippet = row.get("snippet") or {}
                video_id = str((snippet.get("resourceId") or {}).get("videoId") or (row.get("contentDetails") or {}).get("videoId") or "")
                if not VIDEO_ID.fullmatch(video_id):
                    continue
                items.append({
                    "id": video_id,
                    "title": str(snippet.get("title") or "Video"),
                    "uploader": str(snippet.get("videoOwnerChannelTitle") or ""),
                    "url": f"https://www.youtube.com/watch?v={video_id}",
                    "playlist_index": int(snippet.get("position") or 0) + 1,
                })
            token = str(body.get("nextPageToken") or "")
            if not token or token in seen_tokens or not body.get("items"):
                break
            seen_tokens.add(token)
        return {"status": "ok", "items": items[:max_items], "truncated": bool(token and len(items) >= max_items)}
    except (requests.RequestException, ValueError, TypeError):
        return {"status": "error", "items": []}
