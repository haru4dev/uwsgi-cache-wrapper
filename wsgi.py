from __future__ import annotations

import json
from typing import Any

from src.cache_wrapper import memoize, _make_namespace
from src.backend import GlobalProcessCache
import time


@memoize(ttl=2)
def add(a: int, b: int):
    # 非冪等な値(ts)を含め、キャッシュヒット時に差分が出ないことを検証可能にする
    return {"value": a + b, "ts": time.time()}


def app(environ: dict[str, Any], start_response):
    path = environ.get("PATH_INFO", "")
    if path == "/add":
        try:
            qs = environ.get("QUERY_STRING", "")
            params = dict(p.split("=") for p in qs.split("&") if p)
            a = int(params.get("a", "0"))
            b = int(params.get("b", "0"))
        except Exception:
            start_response("400 Bad Request", [("Content-Type", "application/json")])
            return [json.dumps({"error": "bad params"}).encode("utf-8")]

        payload = add(a, b)
        start_response("200 OK", [("Content-Type", "application/json")])
        return [json.dumps(payload).encode("utf-8")]

    if path == "/del":
        try:
            qs = environ.get("QUERY_STRING", "")
            params = dict(p.split("=") for p in qs.split("&") if p)
            a = int(params.get("a", "0"))
            b = int(params.get("b", "0"))
        except Exception:
            start_response("400 Bad Request", [("Content-Type", "application/json")])
            return [json.dumps({"error": "bad params"}).encode("utf-8")]

        namespace = _make_namespace(add)
        key_tuple = ((a, b), ())
        key = f"{namespace}:{repr(key_tuple)}"
        deleted = GlobalProcessCache().delete(key)
        start_response("200 OK", [("Content-Type", "application/json")])
        return [json.dumps({"deleted": deleted}).encode("utf-8")]

    start_response("404 Not Found", [("Content-Type", "text/plain")])
    return [b"not found"]


