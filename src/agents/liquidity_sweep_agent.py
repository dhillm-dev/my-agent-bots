from __future__ import annotations
import asyncio
from .base import BaseAgent
from src.bus import EventBus
from src.utils.alerts import make_signal

class LiquiditySweepAgent(BaseAgent):
    def __init__(self, bus: EventBus):
        super().__init__("liquidity_sweep_agent")
        self.bus = bus

    async def run(self):
        # Placeholder: periodically emit fake signals for demo
        while True:
            signal = make_signal("BUY", "BTC/USDT", sl=67000, tp=69000)
            await self.bus.publish("signals.strategy", signal)
            self.log.info("wfl-swarm.signal", signal=signal)
            await asyncio.sleep(120)