from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Any

from loguru import logger


@dataclass
class OrderResult:
    ok: bool
    order_id: str
    side: str
    token_id: str
    size: float
    price: float
    raw: dict[str, Any]


class PaperTrader:
    def place_order(self, side: str, token_id: str, size: float, price: float) -> OrderResult:
        order_id = f"paper-{uuid.uuid4().hex[:12]}"
        logger.info("Paper order {} {} size={} price={}", side, token_id, size, price)
        return OrderResult(
            ok=True,
            order_id=order_id,
            side=side,
            token_id=token_id,
            size=size,
            price=price,
            raw={"mode": "paper"},
        )


class PolymarketTrader:
    def __init__(self, host: str, private_key: str) -> None:
        from py_clob_client.client import ClobClient  # type: ignore

        self.client = ClobClient(host, key=private_key)

    def place_order(self, side: str, token_id: str, size: float, price: float) -> OrderResult:
        response = self.client.create_and_post_order(
            token_id=token_id,
            side=side,
            size=size,
            price=price,
        )

        order_id = str(response.get("orderID", response.get("id", "unknown")))
        return OrderResult(
            ok=True,
            order_id=order_id,
            side=side,
            token_id=token_id,
            size=size,
            price=price,
            raw=response,
        )

