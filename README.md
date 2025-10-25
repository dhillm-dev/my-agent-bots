# Trading Agent Hub

A comprehensive multi-agent trading system built with FastAPI, Redis, and asyncio. This system orchestrates multiple specialized trading agents that work together to analyze markets, generate signals, manage risk, and execute trades across different platforms.

## Architecture

- Event-driven with a Redis-backed `EventBus` for pub/sub
- FastAPI app providing webhooks, MT5 bridge, and control endpoints
- Modular agents that start/stop via API and on app startup
- Providers for CCXT (crypto), MetaTrader5, and yfinance (stocks/ETFs)

## Quickstart

- Requires Python 3.11+
- Copy environment template:

```
cp .env.example .env
```

- Configure `config.yaml` and `.env`
- Install deps:

```
pip install -r requirements.txt
```

- Run locally:

```
uvicorn src.app:app --host 0.0.0.0 --port 8000 --reload
```

- Check health:

```
curl http://localhost:8000/health
```

Should return:

```
{"status":"ok","version":"0.1.0"}
```

## Configuration

- `.env` for secrets and API keys
- `config.yaml` for app and agent defaults

Example `.env` keys:

```
API_KEY=your-secret-api-key
REDIS_URL=redis://localhost:6379
BINANCE_API_KEY=...
BINANCE_SECRET=...
MT5_LOGIN=...
MT5_PASSWORD=...
MT5_SERVER=...
OPENAI_API_KEY=...
```

## API

- `GET /health` — health check
- `POST /agents/control` — start/stop agents (`{"agent": "universe", "action": "start"}`)
- `POST /tv/tradingview` — TradingView webhook (requires `X-API-Key`)
- `POST /mt5/order` — place MT5 order
- `GET /mt5/positions` — MT5 open positions
- `GET /universe/top` — top-ranked symbols

Authentication: provide `X-API-Key: <API_KEY>` in headers for all endpoints.

## TradingView Webhook Example

```
POST /tv/tradingview
Headers: X-API-Key: <API_KEY>
Body:
{
  "symbol": "BTCUSDT",
  "action": "BUY",
  "sl": 67000,
  "tp": 69000,
  "timestamp": "2024-01-01T12:00:00Z"
}
```

## Agents

- UniverseAgent — selects and stores top symbols (`universe.top`)
- LiquiditySweepAgent — demo agent publishing `BUY` signals to `signals.strategy`
- StrategyAgent — LLM swarm voting, forwards approved signals to `trades.exec`
- TradingAgent — initializes CCXT/MT5, logs trade execution (placeholder)
- RiskAgent — loads `RiskRules`, monitors `trades.exec` (placeholder)

Additional skeletons exist for Copy, Whale, Sentiment, ListingArb, Funding, Liquidation, ChartAnalysis, Swarm, and RBIProxy.

## Providers & Utils

- CCXTMarket — Binance market/limit order creation
- YFMarket — pull yfinance ticker data
- MT5Client — safe import, connect, list positions, order placeholder
- LLMSwarm — 6-model majority vote, bias towards "BUY" for demo
- Utils: `tv_schema` (Pydantic), `risk` (dataclass rules), `alerts` (signal builder), `ta` (ATR/ADX proxy)

## Strategies

- `wf_swarm.confirm()` — approves BUY signals (demo)
- `weinstein_stage2.rank()` — placeholder ranking strategy

## Event Bus Channels

- `signals.tv` — TradingView alerts
- `signals.strategy` — strategy candidate signals
- `trades.exec` — approved trades for execution
- `universe.top` — ranked symbols

## Project Structure

```
agent-hub/
  src/
    app.py          # FastAPI app + lifespan that starts core agents
    bus.py          # Redis-backed EventBus
    settings.py     # Pydantic settings loader
    routers/        # tv, mt5, universe APIs
    utils/          # schemas, risk rules, TA helpers
    providers/      # ccxt, mt5, yfinance, llm swarm
    agents/         # core + skeleton agents
    strategies/     # demo strategies
  data/
  config.yaml
  .env.example
  requirements.txt
  Dockerfile
  docker-compose.yml
  scripts/
  README.md
```

## Testing

```
pip install pytest pytest-asyncio httpx
python -m pytest test_basic.py -v
```

Covers health endpoint, API key auth, and event bus fallback.

## Docker

```
docker compose up -d --build
```

Starts `api` and `redis` services.

## Notes

- Replace use of `datetime.utcnow()` with timezone-aware `datetime.now(datetime.UTC)` when extending timestamps.
- MT5 order placement is currently a placeholder; integrate real logic per your broker/bridge requirements.
- For production, secure your API key and restrict webhook sources.