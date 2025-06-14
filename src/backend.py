from __future__ import annotations

from threading import Lock
from typing import Optional

from .constants import DEFAULT_TTL_SECONDS


class GlobalProcessCache:
    _instance: Optional["GlobalProcessCache"] = None
    _lock: Lock = Lock()

    def __new__(cls) -> "GlobalProcessCache":
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._init_storage()
        return cls._instance

    def _init_storage(self) -> None:
        try:
            import uwsgi
        except Exception as exc:
            raise RuntimeError("uWSGI is required in production runtime") from exc
        self._uwsgi = uwsgi

    def get(self, key: str) -> Optional[bytes]:
        return self._uwsgi.cache_get(key)

    def set(self, key: str, value: bytes, ttl: int = DEFAULT_TTL_SECONDS) -> bool:
        return bool(self._uwsgi.cache_set(key, value, ttl))

    def delete(self, key: str) -> bool:
        return bool(self._uwsgi.cache_del(key))


