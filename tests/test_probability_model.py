from __future__ import annotations

import unittest

from model.probability_model import predict_up_probability


class TestProbabilityModel(unittest.TestCase):
    def test_neutral_features_returns_half(self) -> None:
        result = predict_up_probability({"momentum": 0.0, "volatility": 0.0, "orderflow": 0.0})
        self.assertAlmostEqual(result, 0.5, places=10)

    def test_positive_features_raise_probability(self) -> None:
        result = predict_up_probability({"momentum": 0.10, "volatility": 0.01, "orderflow": 0.20})
        self.assertGreater(result, 0.5)

    def test_negative_features_lower_probability(self) -> None:
        result = predict_up_probability({"momentum": -0.10, "volatility": 0.02, "orderflow": -0.20})
        self.assertLess(result, 0.5)

    def test_clamps_upper_bound(self) -> None:
        result = predict_up_probability({"momentum": 10.0, "volatility": 0.0, "orderflow": 10.0})
        self.assertEqual(result, 0.99)

    def test_clamps_lower_bound(self) -> None:
        result = predict_up_probability({"momentum": -10.0, "volatility": 1.0, "orderflow": -10.0})
        self.assertEqual(result, 0.01)


if __name__ == "__main__":
    unittest.main()

