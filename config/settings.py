from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field, ValidationError


class StreamSettings(BaseModel):
    binance_enabled: bool = True
    coinbase_enabled: bool = True


class RiskSettings(BaseModel):
    max_trades_per_round: int = 1
    max_daily_trades: int = 30
    cooldown_rounds_after_loss: int = 1


class BotSettings(BaseModel):
    private_key: str = "REPLACE_ME"
    rpc_url: str = "https://polygon-rpc.com"
    polymarket_host: str = "https://clob.polymarket.com"
    market_slug: str = "btc-5m-up-down"
    token_id_yes: str = "REPLACE_YES_TOKEN_ID"
    token_id_no: str = "REPLACE_NO_TOKEN_ID"

    mode: Literal["paper", "live"] = "paper"
    trading_enabled: bool = False

    position_size: float = 10.0
    trade_threshold: float = 0.08
    decision_interval_seconds: float = 1.0
    feature_window_seconds: int = 60

    stream: StreamSettings = Field(default_factory=StreamSettings)
    risk: RiskSettings = Field(default_factory=RiskSettings)
    trade_log_path: str = "logs/trades.jsonl"


def load_settings(path: str | Path) -> BotSettings:
    settings_path = Path(path)
    if not settings_path.exists():
        raise FileNotFoundError(f"Settings file not found: {settings_path}")

    with settings_path.open("r", encoding="utf-8") as fh:
        raw = yaml.safe_load(fh) or {}

    try:
        return BotSettings.model_validate(raw)
    except ValidationError as exc:
        raise ValueError(f"Invalid settings at {settings_path}: {exc}") from exc

