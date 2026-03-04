# Crypto Trading Skill

A cryptocurrency trading skill for OpenClaw that enables market analysis, backtesting, and automated trading on Binance.

## Overview

This skill provides a complete trading system including:
- Real-time market data from Binance
- Technical analysis indicators (MA, EMA, RSI, MACD, Bollinger Bands, etc.)
- Candlestick pattern recognition
- Strategy DSL for defining trading rules
- Backtesting engine for strategy validation
- Paper trading for risk-free testing
- Live trading with safety controls
- Feishu notifications for trade confirmations

## Safety Features

- **Paper trading by default**: All trades are simulated unless explicitly enabled
- **Daily limits**: Maximum daily trading amount ($5000 default)
- **Auto-execute threshold**: Small trades (<$200) execute automatically
- **Confirmation required**: Larger trades require Feishu confirmation
- **Testnet mode**: Binance client uses testnet by default

## Commands

### Market Data

```
price BTCUSDT              # Get current price
klines BTCUSDT 1h          # Get hourly candlesticks
klines ETHUSDT 15m         # Get 15-minute candlesticks
```

### Bot Control

```
status                     # Show bot status
start                      # Start trading bot (paper mode)
stop                       # Stop trading bot
```

### Trading

```
buy BTCUSDT 100            # Buy $100 worth (paper trade)
sell BTCUSDT 50            # Sell $50 worth (paper trade)
```

### Backtesting

```
backtest BTCUSDT 30d       # Backtest last 30 days
backtest ETHUSDT 7d        # Backtest last 7 days
```

### Help

```
help                       # Show all commands
```

## Configuration

Edit `config.yaml` to customize:

```yaml
exchange:
  name: binance
  testnet: true
  
risk_control:
  auto_execute_limit: 200   # Auto-execute below this amount
  confirmation_limit: 1000  # Require confirmation above this
  daily_limit: 5000         # Maximum daily trading amount
  timeout_seconds: 60       # Confirmation timeout

notification:
  feishu_webhook: ""        # Feishu webhook URL
  
initial_balance: 10000      # Starting balance for backtests
```

## Strategy DSL

Define strategies in `strategies/` directory using YAML:

```yaml
name: ma_cross
symbol: BTCUSDT
timeframe: 1h
entry:
  condition: "close > sma_20 and rsi < 70"
  action: buy
  amount: 100
exit:
  take_profit: 0.05    # 5% profit target
  stop_loss: 0.02      # 2% stop loss
risk:
  max_position: 500
  max_trades_per_day: 5
```

### Supported Indicators in Conditions

- `close`, `open`, `high`, `low`, `volume` - OHLCV data
- `sma_10`, `sma_20`, `sma_50` - Simple Moving Averages
- `ema_12`, `ema_26` - Exponential Moving Averages
- `rsi`, `rsi_14` - Relative Strength Index
- `macd`, `macd_signal`, `macd_hist` - MACD indicator
- `bb_upper`, `bb_middle`, `bb_lower` - Bollinger Bands

### Example Strategies

**Trend Following:**
```yaml
entry:
  condition: "ema_12 > ema_26 and close > sma_20"
  action: buy
  amount: 100
```

**Mean Reversion:**
```yaml
entry:
  condition: "rsi < 30 and close < bb_lower"
  action: buy
  amount: 100
```

## Architecture

```
src/
├── bot/              # TradingBot orchestrator
├── data/             # Data clients (Binance, WebSocket, Storage)
├── ta/               # Technical analysis (indicators, patterns)
├── strategy/         # Strategy engine and DSL parser
├── backtest/         # Backtesting engine
├── trade/            # Trade execution
├── risk/             # Risk management
├── notify/           # Notifications (Feishu)
├── config.py         # Configuration
└── skill/            # OpenClaw skill interface
```

## Development

Run tests:
```bash
pytest tests/ -v
```

Run with coverage:
```bash
pytest tests/ --cov=src
```

## License

MIT
