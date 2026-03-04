import asyncio
from typing import Dict, Any, Optional
from pathlib import Path
from ..config import CryptoTradingConfig
from ..data.binance_client import BinanceClient
from ..data.websocket_client import MarketDataStream
from ..notify.feishu import FeishuNotifier
from ..strategy.models import StrategyConfig
from ..strategy.dsl_parser import DSLParser
from ..strategy.engine import StrategyEngine
from ..trade.executor import TradeExecutor
from ..risk.controller import RiskController


class TradingBot:
    """Main trading bot orchestrator."""
    
    def __init__(self, config: CryptoTradingConfig, paper: bool = True):
        self.config = config
        self.paper_mode = paper
        
        # Initialize components
        self.client = BinanceClient(testnet=True)
        self.notifier = FeishuNotifier()
        self.executor = TradeExecutor(config, self.client, self.notifier, paper=paper)
        self.strategy_engine = StrategyEngine()
        self.risk_controller = RiskController(config.risk_control)
        
        # State
        self._is_running = False
        self._strategy: Optional[StrategyConfig] = None
        self._ws_client: Optional[MarketDataStream] = None
    
    @property
    def is_running(self) -> bool:
        return self._is_running
    
    def load_strategy(self, filepath: str):
        """Load strategy from YAML file."""
        parser = DSLParser()
        self._strategy = parser.parse_file(filepath)
    
    def set_strategy(self, strategy: StrategyConfig):
        """Set strategy directly."""
        self._strategy = strategy
    
    def start(self):
        """Start the trading bot."""
        if self._is_running:
            return
        
        self._is_running = True
    
    def stop(self):
        """Stop the trading bot."""
        self._is_running = False
    
    def get_status(self) -> Dict[str, Any]:
        """Get current bot status."""
        daily_status = self.risk_controller.get_daily_status()
        positions = self.executor.get_positions()
        
        return {
            "is_running": self._is_running,
            "paper_mode": self.paper_mode,
            "strategy": self._strategy.name if self._strategy else None,
            "positions": positions,
            "daily_pnl": 0.0,  # Would calculate from trades
            "daily_total": daily_status["total_amount"],
            "daily_remaining": daily_status["remaining"],
            "daily_limit": daily_status["limit"]
        }
    
    def get_positions(self) -> Dict[str, float]:
        """Get current positions."""
        return self.executor.get_positions()
    
    def execute_signal(self, signal: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a trading signal."""
        if not self._is_running:
            return {"status": "rejected", "reason": "Bot not running"}
        
        return self.executor.execute(
            symbol=signal["symbol"],
            side=signal["action"],
            amount=signal["amount"]
        )
    
    def run_backtest(self, data, strategy: Optional[StrategyConfig] = None):
        """Run backtest on historical data."""
        from ..backtest.engine import BacktestEngine
        
        strategy = strategy or self._strategy
        if not strategy:
            raise ValueError("No strategy loaded")
        
        engine = BacktestEngine(initial_balance=self.config.initial_balance)
        return engine.run(strategy, data)
    
    def fetch_market_data(self, symbol: str, timeframe: str = "1h", limit: int = 100):
        """Fetch market data from exchange."""
        klines = self.client.get_klines(symbol, timeframe, limit=limit)
        
        import pandas as pd
        # OHLCV format: [timestamp, open, high, low, close, volume]
        df = pd.DataFrame(klines, columns=[
            "timestamp", "open", "high", "low", "close", "volume"
        ])
        df = df.astype(float)
        
        return df
