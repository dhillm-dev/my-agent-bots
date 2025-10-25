from __future__ import annotations
import pandas as pd
import numpy as np

def calculate_atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    """Calculate Average True Range"""
    tr1 = high - low
    tr2 = abs(high - close.shift())
    tr3 = abs(low - close.shift())
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    return tr.rolling(window=period).mean()

def calculate_adx_proxy(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> float:
    """Simple ADX proxy using price volatility"""
    atr = calculate_atr(high, low, close, period)
    return float(atr.iloc[-1] / close.iloc[-1] * 100) if len(atr) > 0 else 0.0