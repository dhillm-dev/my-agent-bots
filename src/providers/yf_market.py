from __future__ import annotations
import yfinance as yf

def fetch_ticker_data(symbol: str, period: str = "1mo", interval: str = "1d"):
    return yf.Ticker(symbol).history(period=period, interval=interval)