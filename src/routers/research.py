from __future__ import annotations
from fastapi import APIRouter, HTTPException
from src.providers import pplx_finance

router = APIRouter()


@router.get("/tradability/{symbol}")
async def tradability(symbol: str):
    try:
        return await pplx_finance.score_tradability(symbol)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/thesis/{symbol}/{side}")
async def thesis(symbol: str, side: str):
    try:
        return await pplx_finance.thesis_yes_no(symbol, side)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))