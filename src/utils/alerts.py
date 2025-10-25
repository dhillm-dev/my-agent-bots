from __future__ import annotations
import json
from datetime import datetime, UTC


def make_signal(action: str, symbol: str, sl: float, tp: float) -> dict:
    return {
        "action": action.upper(),
        "symbol": symbol,
        "sl": sl,
        "tp": tp,
        "timestamp": datetime.now(UTC).isoformat(),
    }