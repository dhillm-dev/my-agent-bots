from __future__ import annotations
import asyncio
from typing import AsyncIterator
import contextlib

try:
    import redis.asyncio as aioredis  # type: ignore
except Exception:
    aioredis = None

CHANNELS = {
    "signals.tv",
    "signals.strategy",
    "universe.top",
    "trades.exec",
}

class EventBus:
    def __init__(self, redis_url: str | None = None):
        self.redis_url = redis_url
        self._queues: dict[str, asyncio.Queue] = {ch: asyncio.Queue() for ch in CHANNELS}
        self._redis = None

    async def connect(self):
        if aioredis and self.redis_url:
            try:
                self._redis = aioredis.from_url(self.redis_url)
                # test connection
                await self._redis.ping()
            except Exception:
                self._redis = None

    async def publish(self, channel: str, message: dict):
        if self._redis:
            await self._redis.publish(channel, str(message))
        else:
            await self._queues[channel].put(message)

    async def subscribe(self, channel: str) -> AsyncIterator[dict]:
        if self._redis:
            pubsub = self._redis.pubsub()
            await pubsub.subscribe(channel)
            async def gen():
                async for m in pubsub.listen():
                    if m and m.get("type") == "message":
                        yield {"raw": m.get("data")}
            return gen()
        else:
            async def gen():
                while True:
                    msg = await self._queues[channel].get()
                    yield msg
            return gen()

    async def close(self):
        with contextlib.suppress(Exception):
            if self._redis:
                await self._redis.close()