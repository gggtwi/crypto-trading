import re
from typing import Dict, Any, Optional
from ..bot.trading_bot import TradingBot
from ..config import CryptoTradingConfig


class CryptoTradingSkill:
    """OpenClaw skill interface for crypto trading."""
    
    name = "crypto-trading"
    description = "Cryptocurrency trading and market analysis"
    
    def __init__(self, config: Optional[CryptoTradingConfig] = None):
        self.config = config or CryptoTradingConfig()
        self.bot = TradingBot(self.config, paper=True)
        self._command_handlers = {
            r"^price\s+(\w+)": self._handle_price,
            r"^status$": self._handle_status,
            r"^backtest\s+(\w+)\s+(\d+[dw])": self._handle_backtest,
            r"^(buy|sell)\s+(\w+)\s+([\d.]+)": self._handle_trade,
            r"^klines?\s+(\w+)(?:\s+(\w+))?": self._handle_klines,
            r"^help$": self._handle_help,
            r"^start$": self._handle_start,
            r"^stop$": self._handle_stop,
        }
    
    def handle_command(self, command: str) -> Dict[str, Any]:
        """Parse and execute a natural language command."""
        command = command.strip().lower()
        
        for pattern, handler in self._command_handlers.items():
            match = re.match(pattern, command)
            if match:
                return handler(match)
        
        return {"error": "Unknown command. Type 'help' for available commands."}
    
    def _handle_price(self, match) -> Dict[str, Any]:
        """Handle price query."""
        symbol = match.group(1).upper()
        
        try:
            ticker = self.bot.client.get_ticker_price(symbol)
            return {
                "symbol": symbol,
                "price": ticker["price"],
                "bid": ticker.get("bid"),
                "ask": ticker.get("ask")
            }
        except Exception as e:
            return {"error": f"Failed to get price: {str(e)}"}
    
    def _handle_status(self, match) -> Dict[str, Any]:
        """Handle status query."""
        return self.bot.get_status()
    
    def _handle_backtest(self, match) -> Dict[str, Any]:
        """Handle backtest command."""
        symbol = match.group(1).upper()
        period = match.group(2)
        
        # Parse period (e.g., "30d")
        days = int(period[:-1])
        
        try:
            # Fetch data
            limit = days * 24  # Hourly candles
            df = self.bot.fetch_market_data(symbol, "1h", limit)
            
            # Load default strategy if not set
            if not self.bot._strategy:
                from ..strategy.models import StrategyConfig, EntryConfig, ActionType
                self.bot.set_strategy(StrategyConfig(
                    name="default",
                    symbol=symbol,
                    timeframe="1h",
                    entry=EntryConfig(
                        condition="close > sma_20",
                        action=ActionType.BUY,
                        amount=100
                    )
                ))
            
            result = self.bot.run_backtest(df)
            return {
                "symbol": symbol,
                "period": period,
                "metrics": result["metrics"],
                "trades": len(result["trades"])
            }
        except Exception as e:
            return {"error": f"Backtest failed: {str(e)}"}
    
    def _handle_trade(self, match) -> Dict[str, Any]:
        """Handle trade command."""
        side = match.group(1)
        symbol = match.group(2).upper()
        amount = float(match.group(3))
        
        if not self.bot.is_running:
            return {"error": "Bot not running. Use 'start' first."}
        
        return self.bot.execute_signal({
            "symbol": symbol,
            "action": side,
            "amount": amount
        })
    
    def _handle_klines(self, match) -> Dict[str, Any]:
        """Handle klines query."""
        symbol = match.group(1).upper()
        interval = match.group(2) or "1h"
        
        try:
            klines = self.bot.client.get_klines(symbol, interval, limit=10)
            return {
                "symbol": symbol,
                "interval": interval,
                "count": len(klines),
                "latest": {
                    "open": klines[-1][1],
                    "high": klines[-1][2],
                    "low": klines[-1][3],
                    "close": klines[-1][4],
                    "volume": klines[-1][5]
                } if klines else None
            }
        except Exception as e:
            return {"error": f"Failed to get klines: {str(e)}"}
    
    def _handle_help(self, match) -> Dict[str, Any]:
        """Show help."""
        return {
            "help": """
Crypto Trading Commands:
  price <SYMBOL>     - Get current price (e.g., price BTCUSDT)
  klines <SYMBOL> [interval] - Get candlestick data
  status             - Show bot status
  start              - Start trading bot
  stop               - Stop trading bot
  buy <SYMBOL> <AMOUNT>  - Buy (paper trade)
  sell <SYMBOL> <AMOUNT> - Sell (paper trade)
  backtest <SYMBOL> <PERIOD> - Run backtest (e.g., backtest BTCUSDT 30d)
  help               - Show this help
"""
        }
    
    def _handle_start(self, match) -> Dict[str, Any]:
        """Start the bot."""
        self.bot.start()
        return {"status": "started", "message": "Bot started in paper trading mode"}
    
    def _handle_stop(self, match) -> Dict[str, Any]:
        """Stop the bot."""
        self.bot.stop()
        return {"status": "stopped", "message": "Bot stopped"}


# Skill metadata for OpenClaw
SKILL_METADATA = {
    "name": "crypto-trading",
    "version": "1.0.0",
    "description": "Cryptocurrency trading and market analysis for Binance",
    "commands": [
        "price <SYMBOL>",
        "klines <SYMBOL> [interval]",
        "status",
        "start",
        "stop", 
        "buy <SYMBOL> <AMOUNT>",
        "sell <SYMBOL> <AMOUNT>",
        "backtest <SYMBOL> <PERIOD>",
        "help"
    ]
}
