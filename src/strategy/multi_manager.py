"""
Multi-Strategy Manager - 多策略并行管理

支持:
- 添加/移除/更新策略
- 并行执行多个策略
- 结果收集和查询
"""

import asyncio
import uuid
from datetime import datetime
from typing import Dict, Any, Optional, Callable, Awaitable
from dataclasses import dataclass, field


@dataclass
class StrategyInfo:
    """策略信息"""
    id: str
    name: str
    symbol: str
    timeframe: str = "1h"
    enabled: bool = True
    config: Dict[str, Any] = field(default_factory=dict)
    last_run: Optional[datetime] = None
    last_signal: Optional[str] = None
    run_count: int = 0


class MultiStrategyManager:
    """多策略管理器"""
    
    def __init__(self):
        self.strategies: Dict[str, StrategyInfo] = {}
        self.results: Dict[str, Any] = {}
    
    def add_strategy(self, config: Dict[str, Any]) -> str:
        """添加策略"""
        strategy_id = str(uuid.uuid4())[:8]
        
        strategy = StrategyInfo(
            id=strategy_id,
            name=config.get("name", "unnamed"),
            symbol=config.get("symbol", "BTCUSDT"),
            timeframe=config.get("timeframe", "1h"),
            enabled=config.get("enabled", True),
            config=config
        )
        
        self.strategies[strategy_id] = strategy
        return strategy_id
    
    def remove_strategy(self, strategy_id: str) -> bool:
        """移除策略"""
        if strategy_id in self.strategies:
            del self.strategies[strategy_id]
            if strategy_id in self.results:
                del self.results[strategy_id]
            return True
        return False
    
    def get_strategy(self, strategy_id: str) -> Optional[StrategyInfo]:
        """获取策略"""
        return self.strategies.get(strategy_id)
    
    def list_strategies(self) -> Dict[str, Dict]:
        """列出所有策略"""
        return {
            sid: {
                "name": s.name,
                "symbol": s.symbol,
                "timeframe": s.timeframe,
                "enabled": s.enabled,
                "last_run": s.last_run.isoformat() if s.last_run else None,
                "run_count": s.run_count
            }
            for sid, s in self.strategies.items()
        }
    
    def update_strategy(self, strategy_id: str, updates: Dict[str, Any]) -> bool:
        """更新策略"""
        if strategy_id not in self.strategies:
            return False
        
        strategy = self.strategies[strategy_id]
        
        for key, value in updates.items():
            if hasattr(strategy, key):
                setattr(strategy, key, value)
            else:
                strategy.config[key] = value
        
        return True
    
    async def run_single(
        self,
        strategy_id: str,
        executor: Callable[[str, Dict], Awaitable[Any]]
    ) -> Optional[Any]:
        """运行单个策略"""
        if strategy_id not in self.strategies:
            return None
        
        strategy = self.strategies[strategy_id]
        
        if not strategy.enabled:
            return None
        
        result = await executor(strategy_id, strategy.config)
        
        # 更新状态
        strategy.last_run = datetime.now()
        strategy.run_count += 1
        if result and "signal" in result:
            strategy.last_signal = result["signal"]
        
        # 保存结果
        self.results[strategy_id] = result
        
        return result
    
    async def run_all(
        self,
        executor: Callable[[str, Dict], Awaitable[Any]]
    ) -> Dict[str, Any]:
        """并行运行所有启用的策略"""
        enabled_strategies = [
            (sid, s) for sid, s in self.strategies.items() if s.enabled
        ]
        
        if not enabled_strategies:
            return {}
        
        # 并行执行
        tasks = [
            self.run_single(sid, executor)
            for sid, _ in enabled_strategies
        ]
        
        await asyncio.gather(*tasks)
        
        return self.results.copy()
    
    def get_results(self) -> Dict[str, Any]:
        """获取所有结果"""
        return self.results.copy()
    
    def get_result(self, strategy_id: str) -> Optional[Any]:
        """获取单个策略结果"""
        return self.results.get(strategy_id)
    
    def clear_results(self):
        """清除所有结果"""
        self.results.clear()
    
    def get_status(self, strategy_id: str) -> Optional[Dict]:
        """获取策略状态"""
        if strategy_id not in self.strategies:
            return None
        
        s = self.strategies[strategy_id]
        return {
            "id": s.id,
            "name": s.name,
            "symbol": s.symbol,
            "timeframe": s.timeframe,
            "enabled": s.enabled,
            "last_run": s.last_run.isoformat() if s.last_run else None,
            "last_signal": s.last_signal,
            "run_count": s.run_count
        }
    
    def enable_strategy(self, strategy_id: str) -> bool:
        """启用策略"""
        return self.update_strategy(strategy_id, {"enabled": True})
    
    def disable_strategy(self, strategy_id: str) -> bool:
        """禁用策略"""
        return self.update_strategy(strategy_id, {"enabled": False})
