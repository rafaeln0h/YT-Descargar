"""Shared queue and persistent-job helpers.

This module intentionally keeps no process state yet. It is the first boundary
around the downloader queue so callers can move state out of ``app_playlist`` in
small, tested steps.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, MutableMapping
from typing import Any

ACTIVE_DOWNLOAD_STATES = frozenset({"iniciando", "analizando", "descargando", "pausado"})
ACTIVE_BATCH_STATES = frozenset({"pending", "starting", "running"})


def is_active_queue_status(status: object) -> bool:
    return status in ACTIVE_DOWNLOAD_STATES


def active_download_count(queues: Iterable[Mapping[str, Any]]) -> int:
    return sum(1 for queue in queues if is_active_queue_status(queue.get("status")))


def sorted_queue_items(queues: Iterable[Mapping[str, Any]]) -> list[Mapping[str, Any]]:
    return sorted(queues, key=lambda item: item.get("queue_id", 0), reverse=True)


def update_queue_state(
    queues: MutableMapping[int, MutableMapping[str, Any]],
    queue_id: int,
    patch: Mapping[str, Any],
) -> MutableMapping[str, Any] | None:
    queue = queues.get(queue_id)
    if queue is None:
        return None
    queue.update(patch)
    return queue


def find_active_duplicate_queue(
    queues: Iterable[Mapping[str, Any]],
    kind: object,
    source_url: object,
    normalize_url: Callable[[object], str],
) -> Any | None:
    target_kind = str(kind or "").strip().lower() or "single"
    normalized_url = normalize_url(source_url)
    for queue in queues:
        if str(queue.get("type") or "").lower() != target_kind:
            continue
        if not is_active_queue_status(queue.get("status")):
            continue
        if normalize_url(queue.get("source_url")) == normalized_url:
            return queue.get("queue_id")
    return None


def batch_signature(kind: object, payload: Mapping[str, Any] | None, normalize_url: Callable[[object], str]) -> str:
    return f"{str(kind or 'single').lower()}|{normalize_url((payload or {}).get('url'))}"


def public_batch_job(item: Mapping[str, Any]) -> dict[str, Any]:
    visible = {key: value for key, value in item.items() if key != "payload"}
    payload = item.get("payload") or {}
    return visible | {
        "source_url": payload.get("url", "") if isinstance(payload, Mapping) else "",
        "type": item.get("kind", "single"),
    }


def has_active_work(
    queues: Iterable[Mapping[str, Any]],
    batch_jobs: Iterable[Mapping[str, Any]],
) -> bool:
    return any(is_active_queue_status(queue.get("status")) for queue in queues) or any(
        item.get("status") in ACTIVE_BATCH_STATES for item in batch_jobs
    )
