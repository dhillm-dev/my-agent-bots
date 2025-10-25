from __future__ import annotations
import time
from typing import Any, Callable, Awaitable

_cache: dict[str, tuple[float, Any]] = {}


async def get_or_set(key: str, ttl: int, fn: Callable[[], Awaitable[Any]]) -> Any:
    now = time.time()
    if key in _cache:
        exp, val = _cache[key]
        if exp > now:
            return val
    val = await fn()
    _cache[key] = (now + ttl, val)
    return val


def clear_cache() -> None:
    _cache.clear()