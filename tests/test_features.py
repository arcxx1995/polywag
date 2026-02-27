from __future__ import annotations

import unittest

from features.momentum import momentum
from features.orderflow import orderflow
from features.volatility import volatility


class TestMomentum(unittest.TestCase):
    def test_returns_zero_for_short_series(self) -> None:
        self.assertEqual(momentum([]), 0.0)
        self.assertEqual(momentum([100.0]), 0.0)

    def test_returns_zero_if_first_price_zero(self) -> None:
        self.assertEqual(momentum([0.0, 10.0]), 0.0)

    def test_computes_expected_change(self) -> None:
        result = momentum([100.0, 105.0, 110.0])
        self.assertAlmostEqual(result, 0.10, places=8)


class TestVolatility(unittest.TestCase):
    def test_returns_zero_for_short_series(self) -> None:
        self.assertEqual(volatility([]), 0.0)
        self.assertEqual(volatility([100.0]), 0.0)

    def test_returns_zero_for_flat_series(self) -> None:
        self.assertAlmostEqual(volatility([100.0, 100.0, 100.0]), 0.0, places=10)

    def test_returns_positive_for_moving_series(self) -> None:
        self.assertGreater(volatility([100.0, 102.0, 101.0, 104.0]), 0.0)


class TestOrderFlow(unittest.TestCase):
    def test_returns_zero_for_short_series(self) -> None:
        self.assertEqual(orderflow([]), 0.0)
        self.assertEqual(orderflow([100.0, 101.0]), 0.0)

    def test_balanced_flow_is_zero(self) -> None:
        result = orderflow([100.0, 101.0, 100.0])
        self.assertAlmostEqual(result, 0.0, places=10)

    def test_all_up_moves_is_one(self) -> None:
        result = orderflow([100.0, 101.0, 102.0, 103.0])
        self.assertAlmostEqual(result, 1.0, places=10)

    def test_mixed_moves_has_expected_score(self) -> None:
        # Changes: +, -, -, +  => up=2, down=2 => 0.0
        result = orderflow([100.0, 101.0, 100.0, 99.0, 100.0])
        self.assertAlmostEqual(result, 0.0, places=10)


if __name__ == "__main__":
    unittest.main()

