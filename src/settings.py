from __future__ import annotations
import os
from pathlib import Path
import yaml
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict

class AppSettings(BaseSettings):
    API_KEY: str = "changeme"
    REDIS_URL: str | None = os.getenv("REDIS_URL")
    USE_SWARM_MODE: bool = False
    BINANCE_API_KEY: str | None = None
    BINANCE_API_SECRET: str | None = None
    MT5_LOGIN: str | None = None
    MT5_PASSWORD: str | None = None
    MT5_SERVER: str | None = None

    model_config = SettingsConfigDict(env_file=Path(__file__).resolve().parents[1] / ".env", env_file_encoding="utf-8", extra="ignore")

class RiskConfig(BaseModel):
    per_trade_pct: float = 0.5
    daily_loss_pct: float = 3.0
    max_positions: int = 5

class UniverseConfig(BaseModel):
    top_n: int = 8
    crypto: list[str] = []
    stocks: list[str] = []

class WeightsConfig(BaseModel):
    liquidity: float = 0.24
    volatility: float = 0.18
    trend: float = 0.22
    adx: float = 0.18
    sentiment: float = 0.10
    flows: float = 0.08

class PplxFinanceProviderConfig(BaseModel):
    enabled: bool = False
    use_in_swarm: bool = False
    use_in_universe: bool = False
    use_in_risk: bool = False
    weight_universe: float = 0.0
    weight_swarm: float = 0.0
    cache_ttl: int = 600

class ProvidersConfig(BaseModel):
    pplx_finance: PplxFinanceProviderConfig = PplxFinanceProviderConfig()

class Config(BaseModel):
    risk: RiskConfig = RiskConfig()
    universe: UniverseConfig = UniverseConfig()
    weights: WeightsConfig = WeightsConfig()
    providers: ProvidersConfig = ProvidersConfig()

class Settings(BaseModel):
    app: AppSettings
    cfg: Config

_cfg_cache: Config | None = None
_app_cache: AppSettings | None = None


def load_yaml_config() -> Config:
    global _cfg_cache
    if _cfg_cache:
        return _cfg_cache
    cfg_path = Path(__file__).resolve().parents[1] / "config.yaml"
    if not cfg_path.exists():
        _cfg_cache = Config()
        return _cfg_cache
    raw = yaml.safe_load(cfg_path.read_text()) or {}
    _cfg_cache = Config(**raw)
    return _cfg_cache


def get_settings() -> Settings:
    global _app_cache
    if not _app_cache:
        _app_cache = AppSettings()
    return Settings(app=_app_cache, cfg=load_yaml_config())