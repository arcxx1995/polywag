from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from config.settings import RiskSettings


@dataclass
class RiskDecision:
    allowed: bool
    reason: str


class RiskManager:
    def __init__(self, settings: RiskSettings) -> None:
        self.settings = settings
        self.trades_this_round = 0
        self.current_round: int | None = None
        self.cooldown_until_round: int | None = None
        self.daily_trade_count = 0
        self.daily_key = self._today_key()

    def _today_key(self) -> str:
        return datetime.now(tz=timezone.utc).strftime("%Y-%m-%d")

    def _roll_day_if_needed(self) -> None:
        today = self._today_key()
        if today != self.daily_key:
            self.daily_key = today
            self.daily_trade_count = 0

    def reset_round(self, round_id: int) -> None:
        if round_id != self.current_round:
            self.current_round = round_id
            self.trades_this_round = 0

    def can_trade(self, round_id: int) -> RiskDecision:
        self._roll_day_if_needed()
        self.reset_round(round_id)

        if self.cooldown_until_round is not None and round_id < self.cooldown_until_round:
            return RiskDecision(False, "cooldown_active")

        if self.trades_this_round >= self.settings.max_trades_per_round:
            return RiskDecision(False, "round_trade_limit")

        if self.daily_trade_count >= self.settings.max_daily_trades:
            return RiskDecision(False, "daily_trade_limit")

        return RiskDecision(True, "ok")

    def record_trade(self) -> None:
        self.trades_this_round += 1
        self.daily_trade_count += 1

    def record_loss(self, round_id: int) -> None:
        self.cooldown_until_round = round_id + self.settings.cooldown_rounds_after_loss

