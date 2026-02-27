from __future__ import annotations

from typing import TypedDict


class FeatureVector(TypedDict):
    momentum: float
    volatility: float
    orderflow: float


def _clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def predict_up_probability(features: FeatureVector) -> float:
    score = (
        0.6 * features["momentum"]
        + 0.3 * features["orderflow"]
        - 0.1 * features["volatility"]
    )
    prob = 0.5 + score
    return _clamp(prob, 0.01, 0.99)

