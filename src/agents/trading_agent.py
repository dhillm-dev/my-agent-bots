from __future__ import annotations
from .base import BaseAgent
from src.bus import EventBus
from src.providers.ccxt_market import CcxtMarket
from src.providers.mt5_client import MT5Client
from src.settings import get_settings

class TradingAgent(BaseAgent):
    def __init__(self, bus: EventBus):
        super().__init__("trading_agent")
        s = get_settings().app
        self.bus = bus
        self.ccxt = CcxtMarket(s.BINANCE_API_KEY, s.BINANCE_API_SECRET)
        self.mt5 = MT5Client(s.MT5_LOGIN, s.MT5_PASSWORD, s.MT5_SERVER)
        self._ccxt_enabled = bool(s.BINANCE_API_KEY and s.BINANCE_API_SECRET)

    async def _execute_trade(self, msg: dict):
        symbol = msg.get("symbol")
        action = msg.get("action")
        price = msg.get("price")
        amount = msg.get("amount")
        volume = msg.get("volume")

        if not symbol or not action:
            self.log.warning("trade.invalid", reason="missing symbol/action", msg=msg)
            return

        # Decide route
        is_crypto = "/" in symbol

        if is_crypto:
            if not self._ccxt_enabled:
                self.log.info("trade.skip", reason="ccxt disabled (no API keys)", symbol=symbol)
                return
            try:
                amt = amount if amount is not None else 0.001
                result = self.ccxt.create_order(symbol, action, amt, price)
                self.log.info("trade.ccxt.executed", symbol=symbol, action=action, amount=amt, result=result)
            except Exception as e:
                self.log.error("trade.ccxt.error", symbol=symbol, error=str(e))
            return
        else:
            # MT5 route
            try:
                if not self.mt5.connect():
                    self.log.info("trade.skip", reason="mt5 connect failed or lib missing", symbol=symbol)
                    return
                vol = volume if volume is not None else 0.1
                result = self.mt5.place_order(symbol, action, vol)
                self.log.info("trade.mt5.executed", symbol=symbol, action=action, volume=vol, result=result)
            except Exception as e:
                self.log.error("trade.mt5.error", symbol=symbol, error=str(e))
            return

    async def run(self):
        async for msg in await self.bus.subscribe("trades.exec"):
            await self._execute_trade(msg)