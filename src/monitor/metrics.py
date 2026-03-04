"""
Performance Metrics - 性能指标收集

支持:
- 交易统计 (次数、盈亏、胜率)
- 信号统计
- 延迟监控
- Prometheus 格式输出
"""

from typing import Dict, List
from collections import defaultdict
from dataclasses import dataclass, field


@dataclass
class MetricsCollector:
    """指标收集器"""
    
    # 交易统计
    trade_count: int = 0
    total_profit: float = 0.0
    total_loss: float = 0.0
    win_count: int = 0
    loss_count: int = 0
    
    # 按交易对统计
    trades_by_symbol: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    trades_by_side: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    
    # 信号统计
    signals_by_type: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    
    # 延迟统计
    latencies: Dict[str, List[float]] = field(default_factory=lambda: defaultdict(list))
    
    # 错误统计
    errors_by_type: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    
    def record_trade(self, symbol: str, side: str, amount: float, price: float):
        """记录交易"""
        self.trade_count += 1
        self.trades_by_symbol[symbol] += 1
        self.trades_by_side[side] += 1
    
    def record_profit(self, amount: float):
        """记录盈利"""
        self.total_profit += amount
        self.win_count += 1
    
    def record_loss(self, amount: float):
        """记录亏损"""
        self.total_loss += amount
        self.loss_count += 1
    
    @property
    def win_rate(self) -> float:
        """胜率"""
        total = self.win_count + self.loss_count
        if total == 0:
            return 0.0
        return self.win_count / total
    
    @property
    def total_pnl(self) -> float:
        """总盈亏"""
        return self.total_profit - self.total_loss
    
    def record_signal(self, signal_type: str):
        """记录信号"""
        self.signals_by_type[signal_type] += 1
    
    def record_latency(self, operation: str, latency_seconds: float):
        """记录延迟"""
        self.latencies[operation].append(latency_seconds)
    
    def get_average_latency(self, operation: str) -> float:
        """获取平均延迟"""
        latencies = self.latencies.get(operation, [])
        if not latencies:
            return 0.0
        return sum(latencies) / len(latencies)
    
    def record_error(self, error_type: str):
        """记录错误"""
        self.errors_by_type[error_type] += 1
    
    def get_summary(self) -> dict:
        """获取摘要"""
        return {
            "trade_count": self.trade_count,
            "total_pnl": self.total_pnl,
            "total_profit": self.total_profit,
            "total_loss": self.total_loss,
            "win_rate": self.win_rate,
            "win_count": self.win_count,
            "loss_count": self.loss_count,
            "signals": dict(self.signals_by_type),
            "trades_by_symbol": dict(self.trades_by_symbol),
            "average_latencies": {
                op: self.get_average_latency(op)
                for op in self.latencies
            }
        }
    
    def reset(self):
        """重置所有指标"""
        self.trade_count = 0
        self.total_profit = 0.0
        self.total_loss = 0.0
        self.win_count = 0
        self.loss_count = 0
        self.trades_by_symbol.clear()
        self.trades_by_side.clear()
        self.signals_by_type.clear()
        self.latencies.clear()
        self.errors_by_type.clear()
    
    def to_prometheus(self) -> str:
        """转换为 Prometheus 格式"""
        lines = []
        
        # 交易计数
        lines.append(f"crypto_trading_trade_count {self.trade_count}")
        
        # 盈亏
        lines.append(f"crypto_trading_total_pnl {self.total_pnl}")
        lines.append(f"crypto_trading_total_profit {self.total_profit}")
        lines.append(f"crypto_trading_total_loss {self.total_loss}")
        
        # 胜率
        lines.append(f"crypto_trading_win_rate {self.win_rate}")
        lines.append(f"crypto_trading_win_count {self.win_count}")
        lines.append(f"crypto_trading_loss_count {self.loss_count}")
        
        # 按交易对
        for symbol, count in self.trades_by_symbol.items():
            lines.append(f'crypto_trading_trades_by_symbol{{symbol="{symbol}"}} {count}')
        
        # 信号统计
        for signal_type, count in self.signals_by_type.items():
            lines.append(f'crypto_trading_signals{{type="{signal_type}"}} {count}')
        
        # 延迟
        for op, avg_latency in {
            op: self.get_average_latency(op) for op in self.latencies
        }.items():
            lines.append(f'crypto_trading_latency_seconds{{operation="{op}"}} {avg_latency}')
        
        # 错误
        for error_type, count in self.errors_by_type.items():
            lines.append(f'crypto_trading_errors{{type="{error_type}"}} {count}')
        
        return "\n".join(lines)
