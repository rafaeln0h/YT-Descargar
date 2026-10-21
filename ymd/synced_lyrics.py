"""Read-only YouTube Music lyrics and local LRC sidecars for timed playback."""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any

from .ytmusic import _load_client

LOGGER = logging.getLogger(__name__)
VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")
LRC_LINE = re.compile(r"^\[(\d{1,3}):(\d{2})\.(\d{1,3})\](.*)$")


def lookup_music_lyrics(video_id: str, *, client: Any | None = None) -> dict[str, Any]:
    if not VIDEO_ID.fullmatch(video_id or ""):
        return {"status": "not_applicable", "text": "", "lines": []}
    resolved = client or _load_client()
    if resolved is None:
        return {"status": "unavailable", "text": "", "lines": []}
    try:
        watch = resolved.get_watch_playlist(videoId=video_id, limit=1)
        tracks = watch.get("tracks") or []
        if not tracks or str(tracks[0].get("videoId") or "") != video_id:
            return {"status": "not_found", "text": "", "lines": []}
        browse_id = str(watch.get("lyrics") or "")
        if not browse_id:
            return {"status": "not_found", "text": "", "lines": []}
        payload = resolved.get_lyrics(browse_id, timestamps=True)
        if not isinstance(payload, dict):
            return {"status": "not_found", "text": "", "lines": []}
        if payload.get("hasTimestamps"):
            lines = []
            for row in payload.get("lyrics") or []:
                try:
                    start = int(getattr(row, "start_time"))
                    content = str(getattr(row, "text")).strip()
                except (AttributeError, TypeError, ValueError):
                    continue
                if content and 0 <= start <= 86_400_000:
                    lines.append({"start_ms": start, "text": content})
            lines.sort(key=lambda line: line["start_ms"])
            return {"status": "ok", "text": "\n".join(line["text"] for line in lines), "lines": lines, "source": "ytmusicapi"} if lines else {"status": "not_found", "text": "", "lines": []}
        text = str(payload.get("lyrics") or "").strip()
        return {"status": "ok" if text else "not_found", "text": text, "lines": [], "source": "ytmusicapi"}
    except Exception as exc:
        LOGGER.info("YouTube Music lyrics unavailable for %s: %s", video_id, type(exc).__name__)
        return {"status": "error", "text": "", "lines": []}


def write_lrc(path: str | Path, lines: list[dict[str, Any]]) -> bool:
    target = Path(path).with_suffix(".lrc")
    if not lines:
        return False
    parts = []
    for line in lines:
        start = int(line["start_ms"])
        content = str(line["text"]).replace("\n", " ").strip()
        if start < 0 or not content:
            continue
        minutes, rest = divmod(start, 60_000)
        seconds, milliseconds = divmod(rest, 1000)
        parts.append(f"[{minutes:02d}:{seconds:02d}.{milliseconds // 10:02d}]{content}")
    if not parts:
        return False
    try:
        with target.open("x", encoding="utf-8") as stream:
            stream.write("\n".join(parts) + "\n")
    except FileExistsError:
        return False
    return True


def read_lrc(path: str | Path) -> list[dict[str, Any]]:
    target = Path(path).with_suffix(".lrc")
    if target.resolve().parent != Path(path).resolve().parent:
        return []
    if not target.is_file() or target.stat().st_size > 2_000_000:
        return []
    lines = []
    for raw in target.read_text(encoding="utf-8", errors="replace").splitlines():
        match = LRC_LINE.match(raw)
        if not match:
            continue
        minutes, seconds, fraction, content = match.groups()
        if not content.strip() or int(seconds) >= 60:
            continue
        milliseconds = int(fraction.ljust(3, "0"))
        lines.append({"start_ms": (int(minutes) * 60 + int(seconds)) * 1000 + milliseconds, "text": content.strip()})
    return sorted(lines, key=lambda line: line["start_ms"])
