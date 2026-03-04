# Crypto Trading Tool

A Python-based cryptocurrency trading tool with technical analysis, backtesting, and risk management capabilities.

## Features

- **Data Management**: Fetch and store kline data from exchanges
- **Technical Analysis**: Built-in indicators and custom analysis tools
- **Strategy Engine**: Define and test trading strategies
- **Backtesting**: Historical strategy performance evaluation
- **Risk Management**: Position sizing and risk controls
- **Notifications**: Feishu integration for alerts

## Project Structure

```
crypto-trading/
├── src/
│   ├── data/       # Data fetching and storage
│   ├── ta/         # Technical analysis
│   ├── strategy/   # Trading strategies
│   ├── backtest/   # Backtesting engine
│   ├── risk/       # Risk management
│   ├── notify/     # Notification system
│   └── skill/      # Agent skills
├── tests/          # Unit tests
├── data/           # Data storage
│   └── klines/     # Kline data files
├── docs/           # Documentation
│   └── plans/      # Development plans
├── config.yaml     # Configuration
└── requirements.txt
```

## Setup

1. Create a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure `config.yaml` with your settings

## Configuration

Edit `config.yaml` to set:
- Exchange settings (default: Binance testnet)
- Risk control limits
- Notification preferences
- Storage paths

## Usage

(To be documented as modules are developed)

## License

MIT
