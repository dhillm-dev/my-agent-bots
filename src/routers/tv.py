from __future__ import annotations
from fastapi import APIRouter, HTTPException, Request
from src.utils.tv_schema import TradingViewAlert

router = APIRouter()

@router.post("/tradingview")
async def tradingview_webhook(alert: TradingViewAlert, request: Request):
    """Receive and validate TradingView alerts, then publish to event bus"""
    try:
        # Convert to dict for bus publishing
        alert_dict = alert.model_dump()
        
        # Get bus from app state
        bus = getattr(request.app.state, 'bus', None)
        if bus:
            await bus.publish("signals.tv", alert_dict)
        
        return {"status": "received", "symbol": alert.symbol, "action": alert.action}
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid alert format: {str(e)}")