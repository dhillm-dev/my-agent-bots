from __future__ import annotations
import asyncio
from pathlib import Path
import structlog

class BaseAgent:
    def __init__(self, name: str):
        self.name = name
        self._task: asyncio.Task | None = None
        self._running = asyncio.Event()
        Path("data/logs").mkdir(parents=True, exist_ok=True)
        self.log = structlog.get_logger(name)

    async def start(self):
        if self._task and not self._task.done():
            return
        self._running.set()
        self._task = asyncio.create_task(self.run())
        self.log.info("agent.start")

    async def stop(self):
        self._running.clear()
        if self._task:
            self._task.cancel()
            self.log.info("agent.stop")

    async def run(self):
        while self._running.is_set():
            await asyncio.sleep(1)