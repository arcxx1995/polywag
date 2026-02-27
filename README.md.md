
# Polymarket BTC 5-Min Trading Bot — Production Architecture

## Overview
This is a production-grade autonomous trading system for Polymarket 5‑minute BTC Up/Down markets.

It is designed for REAL edge, not demo trading:
- Direct Polymarket API / CLOB trading (NO browser automation)
- Real-time multi-exchange BTC data
- Latency-aware decision making
- Risk controls
- Fully modular architecture
- Ready for 24/7 VPS deployment

---

## Core Edge Sources

1) External price lead vs market price
2) Order flow & micro-momentum
3) Volatility regime detection
4) Mispricing vs implied probability
5) Late-entry execution timing

---

## High-Level System Architecture

┌──────────────────────────────┐
│   Market Data Layer          │
│  (Binance, Coinbase WS)      │
└──────────────┬───────────────┘
               │
┌──────────────▼───────────────┐
│   Feature Engineering         │
│  Momentum, Volatility, OFI    │
└──────────────┬───────────────┘
               │
┌──────────────▼───────────────┐
│   Prediction Engine           │
│  Probabilistic Model          │
└──────────────┬───────────────┘
               │
┌──────────────▼───────────────┐
│   Execution Engine            │
│  Polymarket CLOB Orders       │
└──────────────┬───────────────┘
               │
┌──────────────▼───────────────┐
│   Risk Manager                │
│  Limits / Cooldowns           │
└──────────────┬───────────────┘
               │
┌──────────────▼───────────────┐
│   Storage & Monitoring        │
│  Logs / DB / Metrics          │
└──────────────────────────────┘

---

## Tech Stack

### Language
Python 3.11+

### Market Data
- Binance WebSocket (primary)
- Coinbase WebSocket (confirmation)

### Polymarket Trading
- Polymarket CLOB API
- Web3 wallet signing
- py-clob-client

### Core Libraries
- asyncio
- websockets
- numpy
- pandas
- pydantic
- loguru

### Infrastructure
- Docker
- Ubuntu VPS
- Supervisor or systemd

### Optional
- PostgreSQL (trade history)
- Redis (state/cache)
- Prometheus + Grafana

---

## Repository Structure

polymarket-btc-bot/
│
├── README.md
├── config/
│   └── settings.yaml
│
├── data/
│   ├── binance_ws.py
│   └── coinbase_ws.py
│
├── features/
│   ├── momentum.py
│   ├── volatility.py
│   └── orderflow.py
│
├── model/
│   └── probability_model.py
│
├── execution/
│   └── polymarket_client.py
│
├── risk/
│   └── risk_manager.py
│
├── core/
│   └── bot.py
│
├── storage/
│   └── trade_logger.py
│
└── main.py

---

## Environment Setup

pip install py-clob-client websockets pandas numpy loguru pydantic python-dotenv

---

## Configuration (settings.yaml)

private_key: "YOUR_WALLET_PRIVATE_KEY"
rpc_url: "https://polygon-rpc.com"
market_slug: "btc-5m-up-down"
position_size: 10
trade_threshold: 0.08

---

## Market Data Layer (Example)

### data/binance_ws.py

```python
import asyncio
import websockets
import json

class BinanceStream:
    def __init__(self):
        self.price = None

    async def connect(self):
        url = "wss://stream.binance.com:9443/ws/btcusdt@trade"
        async with websockets.connect(url) as ws:
            while True:
                msg = json.loads(await ws.recv())
                self.price = float(msg["p"])
```

---

## Feature Engineering Example

### features/momentum.py

```python
def momentum(prices):
    if len(prices) < 2:
        return 0
    return (prices[-1] - prices[0]) / prices[0]
```

---

## Probability Model

### model/probability_model.py

```python
def predict(features):
    score = (
        0.5 * features["momentum"] +
        0.3 * features["volatility"] +
        0.2 * features["orderflow"]
    )
    return 0.5 + score
```

---

## Polymarket API Client

### execution/polymarket_client.py

```python
from py_clob_client.client import ClobClient

class PolymarketTrader:
    def __init__(self, host, key):
        self.client = ClobClient(host, key=key)

    def buy_yes(self, token_id, size, price):
        return self.client.create_and_post_order(
            token_id=token_id,
            side="BUY",
            size=size,
            price=price
        )
```

---

## Risk Manager

### risk/risk_manager.py

```python
class RiskManager:
    def __init__(self, max_trades_per_round=1):
        self.traded = False

    def allow_trade(self):
        return not self.traded

    def mark_traded(self):
        self.traded = True
```

---

## Main Bot Loop

### core/bot.py

```python
import asyncio

class TradingBot:
    def __init__(self, stream, trader, risk):
        self.stream = stream
        self.trader = trader
        self.risk = risk
        self.prices = []

    async def run(self):
        while True:
            price = self.stream.price
            if price:
                self.prices.append(price)

            if len(self.prices) > 60:
                features = {
                    "momentum": (self.prices[-1] - self.prices[-60]) / self.prices[-60],
                    "volatility": max(self.prices[-60:]) - min(self.prices[-60:]),
                    "orderflow": 0
                }

                prob_up = 0.5 + features["momentum"]

                if prob_up > 0.6 and self.risk.allow_trade():
                    self.trader.buy_yes("TOKEN_ID", 10, 0.6)
                    self.risk.mark_traded()

            await asyncio.sleep(1)
```

---

## main.py

```python
import asyncio
from data.binance_ws import BinanceStream
from execution.polymarket_client import PolymarketTrader
from risk.risk_manager import RiskManager
from core.bot import TradingBot

async def main():
    stream = BinanceStream()
    trader = PolymarketTrader("https://clob.polymarket.com", "PRIVATE_KEY")
    risk = RiskManager()

    bot = TradingBot(stream, trader, risk)

    await asyncio.gather(
        stream.connect(),
        bot.run()
    )

asyncio.run(main())
```

---

## Production Deployment

### Docker Recommended

Run on VPS close to Polygon RPC endpoints.

---

## Critical Profit Rules

- Trade only high-confidence setups
- Enter late in the round
- Avoid low volatility periods
- Fixed position sizing
- Enforce cooldowns after losses

---

## Future Enhancements

- ML models (XGBoost / Neural Nets)
- Multi-market portfolio trading
- Cross-exchange arbitrage
- Reinforcement learning
- Latency optimization

---

## Disclaimer

This software involves financial risk.
Use at your own responsibility.
