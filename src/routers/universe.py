from __future__ import annotations
import json
from pathlib import Path
from fastapi import APIRouter, HTTPException
from src.settings import get_settings

router = APIRouter()

@router.get("/top")
async def get_top_universe():
    """Get top-ranked symbols from Universe Agent"""
    try:
        # Read from file written by Universe Agent
        universe_file = Path("data/universe_top.json")
        if not universe_file.exists():
            # Fallback to config if file doesn't exist yet
            settings = get_settings()
            universe = settings.cfg.universe.crypto + settings.cfg.universe.stocks
            top_n = settings.cfg.universe.top_n
            return {"top": universe[:top_n], "source": "config_fallback"}
        
        data = json.loads(universe_file.read_text())
        return {"top": data.get("top", []), "source": "universe_agent"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get universe: {str(e)}")