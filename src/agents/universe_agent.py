from __future__ import annotations
import asyncio
from .base import BaseAgent
from src.bus import EventBus
from src.settings import get_settings
from src.providers import pplx_finance
from src.utils.cache import get_or_set

class UniverseAgent(BaseAgent):
    def __init__(self, bus: EventBus):
        super().__init__("universe_agent")
        self.bus = bus

    async def score_symbol(self, symbol: str) -> tuple[float, dict]:
        base_score = 0.0
        meta: dict = {}
        # ... compute base_score and fill meta ...

        # Optional PPLX tradability score blending
        cfg = get_settings().cfg.providers.pplx_finance
        if cfg.enabled and cfg.use_in_universe and pplx_finance.API_KEY:
            async def _fetch():
                return await pplx_finance.score_tradability(symbol)
            js = await get_or_set(f"pplx_trad:{symbol}", cfg.cache_ttl, _fetch)
            weight = cfg.weight_universe
            try:
                pplx_score = float(js.get("score", 0))
            except Exception:
                pplx_score = 0.0
            base_score = (1 - weight) * base_score + weight * pplx_score
            if js:
                meta["pplx"] = js

        return base_score, meta

    async def run(self):
        cfg = get_settings().cfg.universe
        symbols = cfg.crypto + cfg.stocks
        ranked = []
        for sym in symbols:
            s, m = await self.score_symbol(sym)
            ranked.append((sym, s, m))
        ranked.sort(key=lambda x: x[1], reverse=True)
        await self.bus.publish("universe.ranked", {"symbols": ranked})
        self.log.info("universe.ranked", count=len(ranked))
        await asyncio.sleep(0)