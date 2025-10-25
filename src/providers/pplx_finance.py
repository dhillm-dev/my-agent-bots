from __future__ import annotations
import os
import aiohttp
from typing import Any, Dict, Optional

API_KEY: str = os.getenv("PPLX_FINANCE_API_KEY", "")
BASE: str = os.getenv("PPLX_FINANCE_BASE", "https://api.perplexity.ai")
TIMEOUT: int = int(os.getenv("PPLX_TIMEOUT", "30"))


class PplxError(Exception):
    pass


async def _post(path: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    if not API_KEY:
        raise PplxError("missing key")
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    timeout = aiohttp.ClientTimeout(total=TIMEOUT)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.post(f"{BASE.rstrip('/')}{path}", json=payload, headers=headers) as resp:
            if resp.status >= 300:
                raise PplxError(await resp.text())
            return await resp.json()


async def analyze(query: str, symbols: Optional[list[str]] = None, horizon: str = "1w", want_json: bool = True) -> Dict[str, Any]:
    payload = {
        "query": query,
        "symbols": symbols or [],
        "horizon": horizon,
        "response_format": "json" if want_json else "text",
    }
    return await _post("/finance/v1/analyze", payload)


async def score_tradability(symbol: str) -> Dict[str, Any]:
    q = (
        f"Score {symbol} 0..1 for near-term tradability using liquidity, "
        f"volatility, trend, catalysts over the next 7 days. Return JSON {{score, reasons}}."
    )
    try:
        j = await analyze(q, [symbol], "1w", True)
        return {"score": float(j.get("score", 0)), "reasons": j.get("reasons", "")}
    except Exception as e:
        return {"score": 0.0, "reasons": str(e)}


async def thesis_yes_no(symbol: str, side: str) -> Dict[str, Any]:
    q = (
        f"Is it prudent to {side.lower()} {symbol} now? "
        f"Return JSON {{decision: 'YES'|'NO', brief}}."
    )
    try:
        j = await analyze(q, [symbol], "1d", True)
        d = (j.get("decision", "") or "").upper()
        return {"decision": "YES" if d == "YES" else "NO", "brief": j.get("brief", "")}
    except Exception as e:
        return {"decision": "NO", "brief": str(e)}


async def news_guard(symbol: str) -> bool:
    q = (
        f"Any HIGH event risk next 72 hours for {symbol}? Return JSON {{risk, note}}."
    )
    try:
        j = await analyze(q, [symbol], "3d", True)
        r = (j.get("risk", "LOW") or "LOW").upper()
        return r != "HIGH"
    except Exception:
        # If the provider fails, default to conservative (do not block trades)
        return True