from __future__ import annotations

from collections.abc import Sequence

import numpy as np


def volatility(prices: Sequence[float]) -> float:
    if len(prices) < 2:
        return 0.0

    arr = np.asarray(prices, dtype=float)
    returns = np.diff(arr) / arr[:-1]
    return float(np.std(returns))

