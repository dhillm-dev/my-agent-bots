from __future__ import annotations
import asyncio
from datetime import datetime, UTC
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.security import HTTPBearer
from pydantic import BaseModel

from src.settings import get_settings
from src.bus import EventBus
from src.agents.universe_agent import UniverseAgent
from src.agents.liquidity_sweep_agent import LiquiditySweepAgent
from src.agents.strategy_agent import StrategyAgent
from src.agents.trading_agent import TradingAgent
from src.agents.risk_agent import RiskAgent
from src.routers import tv, mt5, universe
from src.routers import research

# Global state
bus: EventBus | None = None
agents: dict = {}

class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: str

class AgentControlRequest(BaseModel):
    action: str  # "start" or "stop"
    agent: str | None = None  # specific agent or None for all

async def verify_api_key(x_api_key: str = Header(...)):
    settings = get_settings()
    if x_api_key != settings.app.API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return x_api_key

@asynccontextmanager
async def lifespan(app: FastAPI):
    global bus, agents
    
    # Startup
    settings = get_settings()
    bus = EventBus(settings.app.REDIS_URL)
    await bus.connect()
    
    # Store bus in app state for routers
    app.state.bus = bus
    
    # Initialize agents
    agents = {
        "universe": UniverseAgent(bus),
        "liquidity_sweep": LiquiditySweepAgent(bus),
        "strategy": StrategyAgent(bus),
        "trading": TradingAgent(bus),
        "risk": RiskAgent(bus),
    }
    
    # Start key agents
    await agents["universe"].start()
    await agents["liquidity_sweep"].start()
    await agents["strategy"].start()
    await agents["trading"].start()
    await agents["risk"].start()
    
    yield
    
    # Shutdown
    for agent in agents.values():
        await agent.stop()
    if bus:
        await bus.close()

app = FastAPI(
    title="Agent Hub",
    description="Unified trading and research agents service",
    version="0.1.0",
    lifespan=lifespan
)

# Include routers
app.include_router(tv.router, prefix="/webhooks", dependencies=[Depends(verify_api_key)])
app.include_router(mt5.router, prefix="/bridge/mt5", dependencies=[Depends(verify_api_key)])
app.include_router(universe.router, prefix="/universe", dependencies=[Depends(verify_api_key)])
app.include_router(research.router, prefix="/research", dependencies=[Depends(verify_api_key)])

@app.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(
        status="ok",
        version="0.1.0",
        timestamp=datetime.now(UTC).isoformat()
    )

@app.post("/agents/control")
async def control_agents(
    request: AgentControlRequest,
    _: str = Depends(verify_api_key)
):
    global agents
    
    if request.action not in ["start", "stop"]:
        raise HTTPException(status_code=400, detail="Action must be 'start' or 'stop'")
    
    target_agents = [request.agent] if request.agent else list(agents.keys())
    
    results = {}
    for agent_name in target_agents:
        if agent_name not in agents:
            results[agent_name] = "not_found"
            continue
            
        try:
            if request.action == "start":
                await agents[agent_name].start()
            else:
                await agents[agent_name].stop()
            results[agent_name] = "success"
        except Exception as e:
            results[agent_name] = f"error: {str(e)}"
    
    return {"results": results}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)