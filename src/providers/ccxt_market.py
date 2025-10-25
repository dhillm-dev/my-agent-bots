from __future__ import annotations
import ccxt
from typing import Optional

class CcxtMarket:
    def __init__(self, api_key: Optional[str] = None, api_secret: Optional[str] = None):
        self.exchange = ccxt.binance({
            'apiKey': api_key,
            'secret': api_secret,
            'options': {'defaultType': 'spot'},
            'enableRateLimit': True,
        })

    def create_order(self, symbol: str, side: str, amount: float, price: float | None = None):
        # For simplicity use market orders when price is None
        if price is None:
            return self.exchange.create_market_order(symbol, side.lower(), amount)
        return self.exchange.create_limit_order(symbol, side.lower(), amount, price)