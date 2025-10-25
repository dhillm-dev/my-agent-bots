import pytest
import asyncio
from fastapi.testclient import TestClient
from src.app import app
from src.bus import EventBus
from src.settings import get_settings

def test_health_endpoint():
    """Test health endpoint returns ok status"""
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["version"] == "0.1.0"

def test_api_key_required():
    """Test that endpoints require API key"""
    client = TestClient(app)
    response = client.post("/webhooks/tradingview", json={
        "symbol": "BTC/USDT",
        "action": "BUY",
        "sl": 67000,
        "tp": 69000,
        "timestamp": "2024-01-01T00:00:00"
    })
    assert response.status_code == 422  # Missing header

@pytest.mark.asyncio
async def test_event_bus_fallback():
    """Test event bus works without Redis"""
    bus = EventBus(redis_url=None)
    await bus.connect()
    
    # Test publish/subscribe without Redis
    test_msg = {"test": "message"}
    await bus.publish("signals.tv", test_msg)
    
    # Should work with asyncio queue fallback
    subscriber = await bus.subscribe("signals.tv")
    received = await subscriber.__anext__()
    assert received == test_msg
    
    await bus.close()


def test_tv_webhook_receives_signal():
    """TV webhook should accept valid payload with API key"""
    client = TestClient(app)
    settings = get_settings()
    payload = {
        "symbol": "BTCUSDT",
        "action": "BUY",
        "sl": 67000,
        "tp": 69000,
        "timestamp": "2024-01-01T12:00:00Z"
    }
    response = client.post(
        "/webhooks/tradingview",
        json=payload,
        headers={"X-API-Key": settings.app.API_KEY}
    )
    assert response.status_code == 200
    data = response.json()
    assert data.get("status") == "received"
    assert data.get("symbol") == payload["symbol"]
    assert data.get("action") == payload["action"]


def test_universe_top_endpoint():
    """Universe top should return a list and a source"""
    client = TestClient(app)
    settings = get_settings()
    response = client.get(
        "/universe/top",
        headers={"X-API-Key": settings.app.API_KEY}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data.get("top"), list)
    assert data.get("source") in {"config_fallback", "universe_agent"}


def test_mt5_positions_endpoint_handles_connection_failure():
    """MT5 positions should gracefully 503 if connection fails"""
    client = TestClient(app)
    settings = get_settings()
    response = client.get(
        "/bridge/mt5/positions",
        headers={"X-API-Key": settings.app.API_KEY}
    )
    # Depending on environment, MT5 may not be available
    assert response.status_code in (200, 503)


@pytest.mark.asyncio
async def test_trading_agent_executes_ccxt(monkeypatch):
    """TradingAgent should call CCXT create_order for crypto symbols when enabled"""
    bus = EventBus(redis_url=None)
    await bus.connect()

    from src.agents.trading_agent import TradingAgent
    agent = TradingAgent(bus)

    # Stub ccxt and enable
    class StubCcxt:
        def __init__(self):
            self.calls = []
        def create_order(self, symbol, side, amount, price=None):
            self.calls.append({"symbol": symbol, "side": side, "amount": amount, "price": price})
            return {"id": "stub", "status": "ok"}
    stub = StubCcxt()
    agent.ccxt = stub
    agent._ccxt_enabled = True

    await agent.start()

    trade_msg = {"symbol": "BTC/USDT", "action": "BUY", "amount": 0.002}
    await bus.publish("trades.exec", trade_msg)

    await asyncio.sleep(0.05)
    await agent.stop()

    # Assert stub was called
    assert len(stub.calls) == 1
    call = stub.calls[0]
    assert call["symbol"] == "BTC/USDT"
    assert call["side"] == "BUY"
    assert call["amount"] == 0.002


@pytest.mark.asyncio
async def test_trading_agent_executes_mt5(monkeypatch):
    """TradingAgent should call MT5 place_order for non-crypto symbols when connect succeeds"""
    bus = EventBus(redis_url=None)
    await bus.connect()

    from src.agents.trading_agent import TradingAgent
    agent = TradingAgent(bus)

    class StubMT5:
        def __init__(self):
            self.calls = []
        def connect(self):
            return True
        def place_order(self, symbol, side, volume):
            self.calls.append({"symbol": symbol, "side": side, "volume": volume})
            return {"ticket": 123, "status": "ok"}
    stub = StubMT5()
    agent.mt5 = stub

    await agent.start()

    trade_msg = {"symbol": "EURUSD", "action": "SELL", "volume": 0.2}
    await bus.publish("trades.exec", trade_msg)

    await asyncio.sleep(0.05)
    await agent.stop()

    # Assert stub was called
    assert len(stub.calls) == 1
    call = stub.calls[0]
    assert call["symbol"] == "EURUSD"
    assert call["side"] == "SELL"
    assert call["volume"] == 0.2


@pytest.mark.asyncio
async def test_trading_agent_skips_when_ccxt_disabled(monkeypatch):
    """TradingAgent should skip CCXT execution when disabled"""
    bus = EventBus(redis_url=None)
    await bus.connect()

    from src.agents.trading_agent import TradingAgent
    agent = TradingAgent(bus)

    class StubCcxt:
        def __init__(self):
            self.calls = []
        def create_order(self, symbol, side, amount, price=None):
            self.calls.append({"symbol": symbol, "side": side, "amount": amount, "price": price})
            return {"id": "stub", "status": "ok"}

    stub = StubCcxt()
    agent.ccxt = stub
    agent._ccxt_enabled = False  # explicitly disable

    await agent.start()

    trade_msg = {"symbol": "BTC/USDT", "action": "BUY", "amount": 0.002}
    await bus.publish("trades.exec", trade_msg)

    await asyncio.sleep(0.05)
    await agent.stop()

    assert stub.calls == []


@pytest.mark.asyncio
async def test_trading_agent_skips_when_mt5_connect_fails(monkeypatch):
    """TradingAgent should skip MT5 execution if connect fails"""
    bus = EventBus(redis_url=None)
    await bus.connect()

    from src.agents.trading_agent import TradingAgent
    agent = TradingAgent(bus)

    class StubMT5:
        def __init__(self):
            self.calls = []
        def connect(self):
            return False
        def place_order(self, symbol, side, volume):
            self.calls.append({"symbol": symbol, "side": side, "volume": volume})
            return {"ticket": 123, "status": "ok"}

    stub = StubMT5()
    agent.mt5 = stub

    await agent.start()

    trade_msg = {"symbol": "EURUSD", "action": "SELL", "volume": 0.2}
    await bus.publish("trades.exec", trade_msg)

    await asyncio.sleep(0.05)
    await agent.stop()

    assert stub.calls == []