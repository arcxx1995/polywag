from __future__ import annotations

import unittest

from config.settings import RiskSettings
from risk.risk_manager import RiskManager


class TestRiskManager(unittest.TestCase):
    def test_round_trade_limit_blocks_second_trade(self) -> None:
        manager = RiskManager(RiskSettings(max_trades_per_round=1, max_daily_trades=10, cooldown_rounds_after_loss=1))

        first = manager.can_trade(round_id=100)
        self.assertTrue(first.allowed)
        manager.record_trade()

        second = manager.can_trade(round_id=100)
        self.assertFalse(second.allowed)
        self.assertEqual(second.reason, "round_trade_limit")

    def test_new_round_resets_round_counter(self) -> None:
        manager = RiskManager(RiskSettings(max_trades_per_round=1, max_daily_trades=10, cooldown_rounds_after_loss=1))

        self.assertTrue(manager.can_trade(round_id=100).allowed)
        manager.record_trade()
        self.assertFalse(manager.can_trade(round_id=100).allowed)

        next_round = manager.can_trade(round_id=101)
        self.assertTrue(next_round.allowed)

    def test_daily_trade_limit(self) -> None:
        manager = RiskManager(RiskSettings(max_trades_per_round=10, max_daily_trades=2, cooldown_rounds_after_loss=1))

        self.assertTrue(manager.can_trade(round_id=100).allowed)
        manager.record_trade()
        self.assertTrue(manager.can_trade(round_id=100).allowed)
        manager.record_trade()

        limited = manager.can_trade(round_id=100)
        self.assertFalse(limited.allowed)
        self.assertEqual(limited.reason, "daily_trade_limit")

    def test_cooldown_after_loss(self) -> None:
        manager = RiskManager(RiskSettings(max_trades_per_round=10, max_daily_trades=10, cooldown_rounds_after_loss=2))

        manager.record_loss(round_id=100)
        blocked_now = manager.can_trade(round_id=100)
        blocked_next = manager.can_trade(round_id=101)
        allowed_after = manager.can_trade(round_id=102)

        self.assertFalse(blocked_now.allowed)
        self.assertEqual(blocked_now.reason, "cooldown_active")
        self.assertFalse(blocked_next.allowed)
        self.assertTrue(allowed_after.allowed)

    def test_day_rollover_resets_daily_counter(self) -> None:
        manager = RiskManager(RiskSettings(max_trades_per_round=10, max_daily_trades=1, cooldown_rounds_after_loss=1))

        self.assertTrue(manager.can_trade(round_id=100).allowed)
        manager.record_trade()
        self.assertFalse(manager.can_trade(round_id=100).allowed)

        # Simulate that stored key is stale so next can_trade call rolls the day.
        manager.daily_key = "1900-01-01"
        after_roll = manager.can_trade(round_id=101)
        self.assertTrue(after_roll.allowed)


if __name__ == "__main__":
    unittest.main()

