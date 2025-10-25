from __future__ import annotations
from typing import Optional

try:
    import MetaTrader5 as mt5
except Exception:
    mt5 = None

class MT5Client:
    def __init__(self, login: Optional[str], password: Optional[str], server: Optional[str]):
        self.login = login
        self.password = password
        self.server = server

    def connect(self) -> bool:
        if not mt5:
            return False
        if not mt5.initialize():
            return False
        if self.login and self.password and self.server:
            return mt5.login(int(self.login), password=self.password, server=self.server)
        return True

    def positions(self):
        if not mt5:
            return []
        return mt5.positions_get()

    def place_order(self, symbol: str, side: str, volume: float):
        # Placeholder; real implementation would build MT5 order request
        return {"symbol": symbol, "side": side, "volume": volume, "status": "submitted"}