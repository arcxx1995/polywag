from __future__ import annotations

import asyncio
import json
import time
from collections.abc import Awaitable, Callable

import websockets
from loguru import logger

PriceCallback = Callable[[str, float, float], Awaitable[None]]


class CoinbaseStream:
    source = "coinbase"

    def __init__(self, product_id: str = "BTC-USD") -> None:
        self.product_id = product_id
        self.url = "wss://ws-feed.exchange.coinbase.com"

    async def run(self, on_price: PriceCallback) -> None:
        subscribe_message = {
            "type": "subscribe",
            "channels": [{"name": "ticker", "product_ids": [self.product_id]}],
        }
        backoff = 1

        while True:
            try:
                async with websockets.connect(self.url, ping_interval=20, ping_timeout=20) as ws:
                    await ws.send(json.dumps(subscribe_message))
                    logger.info("Connected Coinbase stream: {}", self.product_id)
                    backoff = 1

                    async for message in ws:
                        payload = json.loads(message)
                        if payload.get("type") != "ticker":
                            continue
                        price = float(payload["price"])
                        ts = time.time()
                        await on_price(self.source, price, ts)
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                logger.warning("Coinbase stream error: {}. Reconnecting in {}s", exc, backoff)
                await asyncio.sleep(backoff)
                backoff = min(backoff * 2, 30)

