from __future__ import annotations

from collections.abc import Sequence


def momentum(prices: Sequence[float]) -> float:
    if len(prices) < 2 or prices[0] == 0:
        return 0.0
    return (prices[-1] - prices[0]) / prices[0]

