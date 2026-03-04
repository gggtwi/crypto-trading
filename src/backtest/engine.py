import pandas as pd
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from ..strategy.models import StrategyConfig
from ..strategy.engine import StrategyEngine

@dataclass
class Trade:
    entry_price: float
    exit_price: float
    amount: float
    entry_time: int
    exit_time: int
    pnl: float

class BacktestEngine:
    """Historical backtesting engine."""
    
    def __init__(self, initial_balance: float = 10000):
        self.initial_balance = initial_balance
        self.strategy_engine = StrategyEngine()
    
    def run(self, strategy: StrategyConfig, data: pd.DataFrame) -> Dict[str, Any]:
        """Run backtest on historical data."""
        df = self.strategy_engine.prepare_indicators(data)
        
        balance = self.initial_balance
        position = 0.0
        entry_price = 0.0
        entry_time = 0
        trades: List[Trade] = []
        equity_curve = [balance]
        
        for i, row in df.iterrows():
            current_price = row["close"]
            
            # Check exit conditions if in position
            if position > 0:
                pnl_pct = (current_price - entry_price) / entry_price
                
                # Take profit
                if strategy.exit and strategy.exit.take_profit:
                    if pnl_pct >= strategy.exit.take_profit:
                        pnl = position * (current_price - entry_price)
                        balance += position * current_price
                        trades.append(Trade(
                            entry_price=entry_price,
                            exit_price=current_price,
                            amount=position,
                            entry_time=entry_time,
                            exit_time=row.get("timestamp", i),
                            pnl=pnl
                        ))
                        position = 0
                        entry_price = 0
                
                # Stop loss
                elif strategy.exit and strategy.exit.stop_loss:
                    if pnl_pct <= -strategy.exit.stop_loss:
                        pnl = position * (current_price - entry_price)
                        balance += position * current_price
                        trades.append(Trade(
                            entry_price=entry_price,
                            exit_price=current_price,
                            amount=position,
                            entry_time=entry_time,
                            exit_time=row.get("timestamp", i),
                            pnl=pnl
                        ))
                        position = 0
                        entry_price = 0
            
            # Check entry conditions if not in position
            if position == 0:
                if self.strategy_engine.evaluate_condition(strategy.entry.condition, row):
                    amount = min(strategy.entry.amount, balance)
                    position = amount / current_price
                    balance -= amount
                    entry_price = current_price
                    entry_time = row.get("timestamp", i)
            
            # Track equity
            equity = balance + position * current_price
            equity_curve.append(equity)
        
        # Close any remaining position
        if position > 0:
            last_price = df.iloc[-1]["close"]
            pnl = position * (last_price - entry_price)
            balance += position * last_price
            trades.append(Trade(
                entry_price=entry_price,
                exit_price=last_price,
                amount=position,
                entry_time=entry_time,
                exit_time=df.iloc[-1].get("timestamp", len(df) - 1),
                pnl=pnl
            ))
        
        # Calculate metrics
        metrics = self._calculate_metrics(trades, equity_curve)
        
        return {
            "initial_balance": self.initial_balance,
            "final_balance": balance,
            "trades": [
                {
                    "entry_price": t.entry_price,
                    "exit_price": t.exit_price,
                    "amount": t.amount,
                    "pnl": t.pnl
                }
                for t in trades
            ],
            "metrics": metrics
        }
    
    def _calculate_metrics(self, trades: List[Trade], equity_curve: List[float]) -> Dict[str, Any]:
        """Calculate performance metrics."""
        if not trades:
            return {
                "total_return": 0.0,
                "win_rate": 0.0,
                "max_drawdown": 0.0,
                "total_trades": 0
            }
        
        # Total return
        total_pnl = sum(t.pnl for t in trades)
        total_return = total_pnl / self.initial_balance
        
        # Win rate
        wins = sum(1 for t in trades if t.pnl > 0)
        win_rate = wins / len(trades) if trades else 0
        
        # Max drawdown
        peak = equity_curve[0]
        max_dd = 0.0
        for eq in equity_curve:
            if eq > peak:
                peak = eq
            dd = (peak - eq) / peak if peak > 0 else 0
            max_dd = max(max_dd, dd)
        
        return {
            "total_return": total_return,
            "win_rate": win_rate,
            "max_drawdown": max_dd,
            "total_trades": len(trades)
        }
