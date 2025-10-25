from pydantic import BaseModel, Field
from typing import Literal

class TradingViewAlert(BaseModel):
    symbol: str = Field(..., examples=["BTC/USDT", "AAPL"])
    action: Literal["BUY", "SELL"]
    sl: float
    tp: float
    timestamp: str