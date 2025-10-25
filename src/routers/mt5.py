from __future__ import annotations
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from src.providers.mt5_client import MT5Client
from src.settings import get_settings

router = APIRouter()

class OrderRequest(BaseModel):
    symbol: str
    side: str  # "BUY" or "SELL"
    volume: float

@router.post("/order")
async def place_mt5_order(order: OrderRequest):
    """Place order via MT5"""
    settings = get_settings().app
    client = MT5Client(settings.MT5_LOGIN, settings.MT5_PASSWORD, settings.MT5_SERVER)
    
    if not client.connect():
        raise HTTPException(status_code=503, detail="MT5 connection failed")
    
    try:
        result = client.place_order(order.symbol, order.side, order.volume)
        return {"status": "submitted", "order": result}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Order failed: {str(e)}")

@router.get("/positions")
async def get_mt5_positions():
    """Get current MT5 positions"""
    settings = get_settings().app
    client = MT5Client(settings.MT5_LOGIN, settings.MT5_PASSWORD, settings.MT5_SERVER)
    
    if not client.connect():
        raise HTTPException(status_code=503, detail="MT5 connection failed")
    
    try:
        positions = client.positions()
        return {"positions": positions or []}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to get positions: {str(e)}")