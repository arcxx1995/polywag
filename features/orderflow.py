from __future__ import annotations

from collections.abc import Sequence


def orderflow(prices: Sequence[float]) -> float:
    if len(prices) < 3:
        return 0.0

    up = 0
    down = 0
    for idx in range(1, len(prices)):
        diff = prices[idx] - prices[idx - 1]
        if diff > 0:
            up += 1
        elif diff < 0:
            down += 1

    total = up + down
    if total == 0:
        return 0.0

    return (up - down) / total

