"""Process-local power management helpers for long downloads."""

from __future__ import annotations

import ctypes
import logging
import platform
import threading
from contextlib import contextmanager
from typing import Iterator

LOGGER = logging.getLogger(__name__)

ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001
ES_AWAYMODE_REQUIRED = 0x00000040


class SleepInhibitor:
    """Keep the machine awake while at least one protected operation is active."""

    def __init__(self, system: str | None = None) -> None:
        self.system = system or platform.system()
        self._lock = threading.Lock()
        self._active = 0
        self._supported = self.system == "Windows"
        self._last_error = ""

    @property
    def active_count(self) -> int:
        with self._lock:
            return self._active

    @property
    def supported(self) -> bool:
        return self._supported

    @property
    def last_error(self) -> str:
        return self._last_error

    def _set_windows_state(self, flags: int) -> bool:
        try:
            result = ctypes.windll.kernel32.SetThreadExecutionState(flags)
        except Exception as exc:
            self._last_error = str(exc)
            LOGGER.warning("No se pudo actualizar el estado de energia: %s", exc)
            return False
        if result == 0:
            self._last_error = "SetThreadExecutionState devolvio 0"
            LOGGER.warning(self._last_error)
            return False
        self._last_error = ""
        return True

    def acquire(self) -> None:
        with self._lock:
            self._active += 1
            if self._active != 1 or not self._supported:
                return
        ok = self._set_windows_state(ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_AWAYMODE_REQUIRED)
        if not ok:
            with self._lock:
                self._supported = False

    def release(self) -> None:
        should_release = False
        with self._lock:
            if self._active <= 0:
                self._active = 0
                return
            self._active -= 1
            should_release = self._active == 0 and self._supported
        if should_release:
            self._set_windows_state(ES_CONTINUOUS)

    @contextmanager
    def prevent_sleep(self) -> Iterator[None]:
        self.acquire()
        try:
            yield
        finally:
            self.release()

    def status(self) -> dict[str, object]:
        return {
            "supported": self.supported,
            "active": self.active_count > 0,
            "active_count": self.active_count,
            "last_error": self.last_error,
            "system": self.system,
        }


POWER_INHIBITOR = SleepInhibitor()
