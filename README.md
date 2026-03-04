# Crypto Trading Tool

A cryptocurrency trading skill for OpenClaw that enables market analysis, strategy development, backtesting, and automated trading on Binance.

## Features

- **Market Data**: Real-time and historical data from Binance
- **Technical Analysis**: 8+ indicators (MA, EMA, RSI, MACD, Bollinger Bands, ATR, OBV, VWAP)
- **Pattern Recognition**: Candlestick patterns (Doji, Hammer, Shooting Star, Engulfing)
- **Strategy DSL**: Define trading strategies in YAML
- **Backtesting**: Test strategies on historical data
- **Paper Trading**: Risk-free simulation mode
- **Live Trading**: Real trading with safety controls
- **Risk Management**: Daily limits, auto-execute thresholds, trade confirmations
- **Notifications**: Feishu integration for trade alerts

## Quick Start

### Installation

```bash
cd crypto-trading
pip install -r requirements.txt
```

### Basic Usage

```python
from src.skill.interface import CryptoTradingSkill

skill = CryptoTradingSkill()

# Get price
result = skill.handle_command("price BTCUSDT")
print(result)  # {'symbol': 'BTCUSDT', 'price': '43250.50', ...}

# Run backtest
result = skill.handle_command("backtest BTCUSDT 30d")
print(result['metrics'])  # {'total_return': 0.15, 'win_rate': 0.65, ...}

# Start paper trading
skill.handle_command("start")
skill.handle_command("buy BTCUSDT 100")
```

### Command Line

```bash
# Available commands:
price BTCUSDT              # Get current price
klines BTCUSDT 1h          # Get candlestick data
status                     # Show bot status
start                      # Start paper trading
stop                       # Stop bot
buy BTCUSDT 100            # Buy (paper trade)
sell BTCUSDT 50            # Sell (paper trade)
backtest BTCUSDT 30d       # Run backtest
help                       # Show all commands
```

## Configuration

Edit `config.yaml`:

```yaml
exchange:
  name: binance
  testnet: true              # Use testnet for safety

risk_control:
  auto_execute_limit: 200    # Auto-execute trades < $200
  confirmation_limit: 1000   # Require confirmation > $1000
  daily_limit: 5000          # Max $5000 per day
  timeout_seconds: 60        # Confirmation timeout

notification:
  feishu_webhook: ""         # Your Feishu webhook URL

initial_balance: 10000       # Starting balance for backtests
```

## Strategy Development

Create strategies in `strategies/` directory:

```yaml
# strategies/my_strategy.yaml
name: trend_following
symbol: BTCUSDT
timeframe: 1h

entry:
  condition: "ema_12 > ema_26 and rsi < 70"
  action: buy
  amount: 100

exit:
  take_profit: 0.05    # 5% profit
  stop_loss: 0.02      # 2% loss

risk:
  max_position: 500
  max_trades_per_day: 5
```

### Supported Indicators

| Indicator | Variable | Description |
|-----------|----------|-------------|
| Price | `close`, `open`, `high`, `low`, `volume` | OHLCV data |
| SMA | `sma_10`, `sma_20`, `sma_50` | Simple Moving Averages |
| EMA | `ema_12`, `ema_26` | Exponential Moving Averages |
| RSI | `rsi`, `rsi_14` | Relative Strength Index |
| MACD | `macd`, `macd_signal`, `macd_hist` | MACD indicators |
| Bollinger | `bb_upper`, `bb_middle`, `bb_lower` | Bollinger Bands |

## Architecture

```
src/
├── bot/              # TradingBot orchestrator
│   └── trading_bot.py
├── data/             # Data layer
│   ├── binance_client.py
│   ├── websocket_client.py
│   ├── database.py
│   ├── kline_storage.py
│   └── crypto_storage.py
├── ta/               # Technical analysis
│   ├── indicators.py
│   └── patterns.py
├── strategy/         # Strategy engine
│   ├── models.py
│   ├── dsl_parser.py
│   └── engine.py
├── backtest/         # Backtesting
│   └── engine.py
├── trade/            # Trade execution
│   └── executor.py
├── risk/             # Risk management
│   └── controller.py
├── notify/           # Notifications
│   └── feishu.py
├── config.py         # Configuration
└── skill/            # OpenClaw interface
    └── interface.py
```

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_indicators.py -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```

## Safety Features

1. **Paper Trading Default**: All trades are simulated unless `paper=False`
2. **Testnet Mode**: Binance client uses testnet by default
3. **Daily Limits**: Maximum trading amount per day
4. **Auto-Execute Threshold**: Small trades execute automatically
5. **Confirmation Required**: Large trades need manual confirmation
6. **Encrypted API Keys**: API keys stored with Fernet encryption

## API Key Setup

1. Create Binance API key at https://www.binance.com/en/my/settings/api-management
2. Enable spot trading permissions only (no withdraw)
3. For testing, use testnet: https://testnet.binance.vision/
4. Store keys securely using the crypto storage module

```python
from src.data.crypto_storage import CryptoStorage

storage = CryptoStorage()
storage.store_api_key("binance", "your_api_key", "your_secret")
```

## Daemon Mode & Deployment

### Background Service

Run the trading bot as a background daemon:

```bash
# Start daemon (paper trading mode)
./scripts/start.sh start

# Check status
./scripts/start.sh status

# Stop daemon
./scripts/start.sh stop

# Live trading (requires confirmation)
./scripts/start.sh live
```

### Direct Python Commands

```bash
# Run as daemon
python3 -m src.main --daemon --paper

# Check status
python3 -m src.main --status

# Stop daemon
python3 -m src.main --stop

# Live trading (dangerous!)
python3 -m src.main --daemon --live
```

### Systemd Service (Linux)

Install as a system service:

```bash
# Copy service file
sudo cp scripts/crypto-trading.service /etc/systemd/system/

# Reload systemd
sudo systemctl daemon-reload

# Enable and start
sudo systemctl enable crypto-trading
sudo systemctl start crypto-trading

# Check status
sudo systemctl status crypto-trading

# View logs
tail -f data/crypto_trading.log
```

### Service Management

| Command | Description |
|---------|-------------|
| `./scripts/start.sh start` | Start paper trading daemon |
| `./scripts/start.sh stop` | Stop daemon |
| `./scripts/start.sh status` | Show status JSON |
| `./scripts/start.sh live` | Start live trading (requires confirmation) |

### Files

- `data/crypto_trading.pid` - PID file for daemon process
- `data/crypto_trading.log` - Daemon log file
- `scripts/crypto-trading.service` - Systemd service definition

## License

MIT

## Contributing

Contributions welcome! Please read the architecture docs and add tests for new features.
