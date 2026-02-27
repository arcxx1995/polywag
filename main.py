from __future__ import annotations

import asyncio
import os

from dotenv import load_dotenv
from loguru import logger

from config.settings import BotSettings, load_settings
from core.bot import TradingBot
from data.binance_ws import BinanceStream
from data.coinbase_ws import CoinbaseStream
from execution.polymarket_client import PaperTrader, PolymarketTrader
from risk.risk_manager import RiskManager
from storage.trade_logger import TradeLogger


def build_trader(settings: BotSettings):
    if settings.mode == "paper":
        return PaperTrader()
    return PolymarketTrader(settings.polymarket_host, settings.private_key)


async def main() -> None:
    load_dotenv()
    settings_path = os.getenv("BOT_SETTINGS", "config/settings.yaml")
    settings = load_settings(settings_path)

    trade_logger = TradeLogger(settings.trade_log_path)
    trader = build_trader(settings)
    risk = RiskManager(settings.risk)
    bot = TradingBot(settings=settings, trader=trader, risk=risk, trade_logger=trade_logger)

    tasks: list[asyncio.Task] = [asyncio.create_task(bot.run())]

    if settings.stream.binance_enabled:
        tasks.append(asyncio.create_task(BinanceStream().run(bot.on_price)))
    if settings.stream.coinbase_enabled:
        tasks.append(asyncio.create_task(CoinbaseStream().run(bot.on_price)))

    logger.info("Starting tasks: {}", len(tasks))
    await asyncio.gather(*tasks)


if __name__ == "__main__":
    asyncio.run(main())

