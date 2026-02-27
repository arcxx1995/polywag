from __future__ import annotations

import asyncio
import json
import time
from collections.abc import Awaitable, Callable

import websockets
from loguru import logger

PriceCallback = Callable[[str, float, float], Awaitable[None]]


class BinanceStream:
    source = "binance"

    def __init__(self, symbol: str = "btcusdt") -> None:
        self.symbol = symbol.lower()
        self.url = f"wss://stream.binance.com:9443/ws/{self.symbol}@trade"

    async def run(self, on_price: PriceCallback) -> None:
        backoff = 1
        while True:
            try:
                async with websockets.connect(self.url, ping_interval=20, ping_timeout=20) as ws:
                    logger.info("Connected Binance stream: {}", self.symbol)
                    backoff = 1
                    async for message in ws:
                        payload = json.loads(message)
                        price = float(payload["p"])
                        ts = payload.get("T", int(time.time() * 1000)) / 1000.0
                        await on_price(self.source, price, ts)
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                logger.warning("Binance stream error: {}. Reconnecting in {}s", exc, backoff)
                await asyncio.sleep(backoff)
                backoff = min(backoff * 2, 30)

