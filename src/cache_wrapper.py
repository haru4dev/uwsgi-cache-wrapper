from __future__ import annotations

import json
from typing import Any, Callable, Tuple, Iterable

from .backend import GlobalProcessCache
from .constants import DEFAULT_TTL_SECONDS


def _make_namespace(func: Callable[..., Any]) -> str:
    owner = getattr(func, "__qualname__", getattr(func, "__name__", ""))
    module = getattr(func, "__module__", "")
    return f"{module}.{owner}"


def memoize(ttl: int = DEFAULT_TTL_SECONDS):
    """引数が同じなら同じ戻り値を返すキャッシュデコレータ"""

    backend = GlobalProcessCache()

    def decorator(func: Callable[..., Any]):
        namespace = _make_namespace(func)

        def wrapper(*args: Any, **kwargs: Any):
            _ensure_primitives(args)
            _ensure_primitives(tuple(kwargs.values()))

            key_tuple: Tuple[Any, Tuple[Tuple[str, Any], ...]] = (args, tuple(kwargs.items()))
            key = f"{namespace}:{repr(key_tuple)}"

            raw = backend.get(key)
            if raw is not None:
                return json.loads(raw.decode("utf-8"))

            result = func(*args, **kwargs)
            try:
                payload = json.dumps(result, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
            except TypeError as exc:
                raise TypeError("Return value must be JSON-serializable") from exc
            backend.set(key, payload, ttl)
            return result

        return wrapper

    return decorator


_PRIMITIVE_TYPES = (str, int, float, bool, type(None))


def _ensure_primitives(items: Iterable[Any]) -> None:
    for value in items:
        if not isinstance(value, _PRIMITIVE_TYPES):
            raise TypeError(f"memoize: non-primitive argument type is not supported: {type(value).__name__}")

