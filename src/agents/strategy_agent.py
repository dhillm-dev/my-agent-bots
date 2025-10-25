from __future__ import annotations
import asyncio
from .base import BaseAgent
from src.bus import EventBus
from src.providers.llm_swarm import LLMSwarm
from src.settings import get_settings
from src.providers import pplx_finance
from src.utils.cache import get_or_set

class StrategyAgent(BaseAgent):
    def __init__(self, bus: EventBus):
        super().__init__("strategy_agent")
        self.bus = bus
        self.swarm = LLMSwarm(use_swarm=get_settings().app.USE_SWARM_MODE)

    async def run(self):
        async for msg in await self.bus.subscribe("signals.strategy"):
            approved = self.swarm.vote(msg)
            if approved:
                symbol = msg.get("symbol")
                side = msg.get("action", "BUY")
                cfg = get_settings().cfg.providers.pplx_finance

                # Optional risk veto using Perplexity finance news guard
                if cfg.enabled and cfg.use_in_risk and pplx_finance.API_KEY:
                    async def _risk_fetch():
                        return await pplx_finance.news_guard(symbol)
                    ok = await get_or_set(f"pplx_risk:{symbol}", cfg.cache_ttl, _risk_fetch)
                    if not ok:
                        self.log.info("strategy.veto", reason="pplx_high_risk", symbol=symbol)
                        await asyncio.sleep(0)
                        continue

                # Optional thesis vote using Perplexity finance
                if cfg.enabled and cfg.use_in_swarm and pplx_finance.API_KEY:
                    async def _vote_fetch():
                        return await pplx_finance.thesis_yes_no(symbol, side)
                    res = await get_or_set(f"pplx_vote:{symbol}:{side}", cfg.cache_ttl, _vote_fetch)
                    decision = (res.get("decision", "NO") or "NO").upper()
                    if decision != "YES":
                        self.log.info("strategy.rejected", reason="pplx_thesis_no", symbol=symbol, side=side)
                        await asyncio.sleep(0)
                        continue

                await self.bus.publish("trades.exec", msg)
                self.log.info("strategy.approved", msg=msg)
            else:
                self.log.info("strategy.rejected", msg=msg)
            await asyncio.sleep(0)