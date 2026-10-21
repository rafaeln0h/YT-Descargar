"""Public, read-only discovery through the already installed ytmusicapi client."""

from __future__ import annotations

import logging
from typing import Any

from .ytmusic import _load_client

LOGGER = logging.getLogger(__name__)
SEARCH_FILTERS = {"songs", "videos", "albums", "artists", "playlists"}


def _thumbnail(row: dict[str, Any]) -> str:
    thumbnails = row.get("thumbnails") or row.get("thumbnail") or []
    if isinstance(thumbnails, dict):
        thumbnails = [thumbnails]
    images = [item for item in thumbnails if isinstance(item, dict) and item.get("url")]
    return str(max(images, key=lambda item: int(item.get("width") or 0))["url"]) if images else ""


def normalize_music_result(row: dict[str, Any]) -> dict[str, Any] | None:
    kind = str(row.get("resultType") or row.get("type") or "").casefold()
    video_id = str(row.get("videoId") or "")
    browse_id = str(row.get("browseId") or "")
    playlist_id = str(row.get("playlistId") or row.get("audioPlaylistId") or "")
    if not playlist_id and browse_id.startswith("VL"):
        playlist_id = browse_id[2:]
    if kind in {"song", "video"} and video_id:
        url = f"https://music.youtube.com/watch?v={video_id}"
    elif kind in {"album", "playlist"} and playlist_id:
        url = f"https://music.youtube.com/playlist?list={playlist_id}"
    elif kind == "artist" and browse_id:
        url = f"https://music.youtube.com/channel/{browse_id}"
    else:
        return None
    artists = row.get("artists") or []
    artist = "; ".join(str(item.get("name")) for item in artists if isinstance(item, dict) and item.get("name"))
    return {
        "type": kind,
        "title": str(row.get("title") or row.get("artist") or ""),
        "artist": artist or str(row.get("artist") or ""),
        "album": str((row.get("album") or {}).get("name") or "") if isinstance(row.get("album"), dict) else "",
        "year": str(row.get("year") or ""),
        "url": url,
        "thumbnail": _thumbnail(row),
        "source": "ytmusicapi",
    }


def discover_music(query: str, *, category: str = "songs", limit: int = 20, client: Any | None = None) -> dict[str, Any]:
    term = query.strip()
    if not term or len(term) > 160:
        raise ValueError("La búsqueda debe tener entre 1 y 160 caracteres")
    if category not in SEARCH_FILTERS:
        raise ValueError("Categoría de búsqueda no válida")
    size = max(1, min(int(limit), 50))
    resolved = client or _load_client()
    if resolved is None:
        return {"status": "unavailable", "items": []}
    try:
        raw = resolved.search(term, filter=category, limit=size)
        if category == "albums":
            for row in raw or []:
                if not isinstance(row, dict) or row.get("playlistId") or not row.get("browseId"):
                    continue
                try:
                    album = resolved.get_album(str(row["browseId"]))
                    if isinstance(album, dict):
                        row["playlistId"] = album.get("audioPlaylistId") or album.get("playlistId")
                except Exception:
                    LOGGER.info("Album playlist lookup unavailable for %s", row["browseId"])
        items = [item for row in (raw or []) if isinstance(row, dict) if (item := normalize_music_result(row))]
        return {"status": "ok", "items": items[:size]}
    except Exception as exc:
        LOGGER.warning("Public YouTube Music search failed: %s", type(exc).__name__)
        return {"status": "error", "items": []}


def music_suggestions(query: str, *, client: Any | None = None) -> list[str]:
    term = query.strip()
    if not term or len(term) > 160:
        return []
    resolved = client or _load_client()
    if resolved is None:
        return []
    try:
        return [str(value) for value in resolved.get_search_suggestions(term)[:10] if isinstance(value, str)]
    except Exception:
        return []


def explore_music(section: str, *, video_id: str = "", client: Any | None = None) -> dict[str, Any]:
    if section not in {"trending", "new_releases", "radio"}:
        raise ValueError("Sección no válida")
    if section == "radio" and (len(video_id) != 11 or not all(char.isalnum() or char in "_-" for char in video_id)):
        raise ValueError("ID de video no válido")
    resolved = client or _load_client()
    if resolved is None:
        return {"status": "unavailable", "items": []}
    try:
        if section == "radio":
            rows = (resolved.get_watch_playlist(videoId=video_id, radio=True, limit=20) or {}).get("tracks") or []
            kind = "song"
        else:
            payload = (resolved.get_explore() or {}).get(section) or []
            rows = payload.get("items") or [] if isinstance(payload, dict) else payload
            kind = "album" if section == "new_releases" else "song"
        items = []
        for row in rows[:20]:
            if not isinstance(row, dict):
                continue
            normalized = normalize_music_result({**row, "resultType": kind})
            if normalized:
                items.append(normalized)
        return {"status": "ok", "items": items}
    except Exception as exc:
        LOGGER.warning("YouTube Music exploration failed: %s", type(exc).__name__)
        return {"status": "error", "items": []}


def public_music_playlist(playlist_id: str, *, limit: int = 2000, client: Any | None = None) -> dict[str, Any]:
    if not playlist_id or len(playlist_id) > 128 or not all(char.isalnum() or char in "_-" for char in playlist_id):
        raise ValueError("ID de playlist no válido")
    resolved = client or _load_client()
    if resolved is None:
        return {"status": "unavailable", "items": []}
    size = max(1, min(int(limit), 5000))
    try:
        payload = resolved.get_playlist(playlist_id, limit=size)
        items = []
        for index, row in enumerate((payload.get("tracks") or [])[:size], 1):
            video_id = str(row.get("videoId") or "") if isinstance(row, dict) else ""
            if len(video_id) != 11:
                continue
            artists = row.get("artists") or []
            artist = "; ".join(str(item.get("name")) for item in artists if isinstance(item, dict) and item.get("name"))
            items.append({
                "id": video_id,
                "title": str(row.get("title") or "Video"),
                "artist": artist,
                "url": f"https://music.youtube.com/watch?v={video_id}",
                "playlist_index": index,
            })
        return {"status": "ok", "title": str(payload.get("title") or "Playlist"), "items": items}
    except Exception as exc:
        LOGGER.warning("YouTube Music playlist unavailable: %s", type(exc).__name__)
        return {"status": "error", "items": []}
