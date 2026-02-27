from __future__ import annotations

import asyncio
import time
from collections import deque
from dataclasses import dataclass
from typing import Any

from loguru import logger

from config.settings import BotSettings
from features.momentum import momentum
from features.orderflow import orderflow
from features.volatility import volatility
from model.probability_model import FeatureVector, predict_up_probability
from risk.risk_manager import RiskManager
from storage.trade_logger import TradeLogger


@dataclass
class Tick:
    source: str
    price: float
    ts: float


class TradingBot:
    def __init__(
        self,
        settings: BotSettings,
        trader: Any,
        risk: RiskManager,
        trade_logger: TradeLogger,
    ) -> None:
        self.settings = settings
        self.trader = trader
        self.risk = risk
        self.trade_logger = trade_logger

        maxlen = max(settings.feature_window_seconds * 30, 500)
        self.ticks: deque[Tick] = deque(maxlen=maxlen)
        self.latest_by_source: dict[str, Tick] = {}

    async def on_price(self, source: str, price: float, ts: float) -> None:
        tick = Tick(source=source, price=price, ts=ts)
        self.latest_by_source[source] = tick
        self.ticks.append(tick)

    def _trim_window(self, now: float) -> None:
        cutoff = now - self.settings.feature_window_seconds
        while self.ticks and self.ticks[0].ts < cutoff:
            self.ticks.popleft()

    def _price_series(self) -> list[float]:
        return [t.price for t in self.ticks]

    def _round_id(self, now: float) -> int:
        return int(now // 300)

    async def run(self) -> None:
        logger.info("Bot loop started (mode={}, trading_enabled={})", self.settings.mode, self.settings.trading_enabled)
        while True:
            now = time.time()
            self._trim_window(now)
            prices = self._price_series()

            if len(prices) >= 20:
                features: FeatureVector = {
                    "momentum": momentum(prices),
                    "volatility": volatility(prices),
                    "orderflow": orderflow(prices),
                }
                prob_up = predict_up_probability(features)
                round_id = self._round_id(now)
                decision = self.risk.can_trade(round_id)

                signal_side: str | None = None
                token_id: str | None = None
                price_limit: float | None = None

                if prob_up >= (0.5 + self.settings.trade_threshold):
                    signal_side = "BUY"
                    token_id = self.settings.token_id_yes
                    price_limit = min(prob_up, 0.99)
                elif prob_up <= (0.5 - self.settings.trade_threshold):
                    signal_side = "BUY"
                    token_id = self.settings.token_id_no
                    price_limit = min(1.0 - prob_up, 0.99)

                if signal_side and token_id:
                    event = {
                        "ts": now,
                        "type": "signal",
                        "prob_up": prob_up,
                        "features": features,
                        "risk_allowed": decision.allowed,
                        "risk_reason": decision.reason,
                        "token_id": token_id,
                        "price_limit": price_limit,
                    }
                    self.trade_logger.log(event)

                    if decision.allowed and self.settings.trading_enabled:
                        result = self.trader.place_order(
                            side=signal_side,
                            token_id=token_id,
                            size=self.settings.position_size,
                            price=float(price_limit),
                        )
                        self.risk.record_trade()
                        self.trade_logger.log(
                            {
                                "ts": now,
                                "type": "order",
                                "result": {
                                    "ok": result.ok,
                                    "order_id": result.order_id,
                                    "side": result.side,
                                    "token_id": result.token_id,
                                    "size": result.size,
                                    "price": result.price,
                                },
                            }
                        )
                        logger.info("Placed order {}", result.order_id)

            await asyncio.sleep(self.settings.decision_interval_seconds)

