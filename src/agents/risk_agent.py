from __future__ import annotations
import asyncio
from .base import BaseAgent
from src.bus import EventBus
from src.settings import get_settings
from src.providers import pplx_finance
from src.utils.cache import get_or_set
from src.utils.risk import RiskRules

class RiskAgent(BaseAgent):
    def __init__(self, bus: EventBus):
        super().__init__("risk_agent")
        self.bus = bus

    async def pre_trade_check(self, symbol: str) -> bool:
        cfg = get_settings().cfg.providers.pplx_finance
        if cfg.enabled and cfg.use_in_risk and pplx_finance.API_KEY:
            async def _fetch():
                return await pplx_finance.news_guard(symbol)
            ok = await get_or_set(f"pplx_risk:{symbol}", cfg.cache_ttl, _fetch)
            if not ok:
                self.log.warn("risk.veto", symbol=symbol, reason="pplx_news_guard")
                return False
        return True

    async def run(self):
        async for msg in await self.bus.subscribe("trades.exec"):
            symbol = msg.get("symbol")
            if not await self.pre_trade_check(symbol):
                await asyncio.sleep(0)
                continue
            self.log.info("risk.monitor", msg=msg)
            await self.bus.publish("trades.risk.approved", msg)
            await asyncio.sleep(0)