import pytest
import asyncio
from unittest.mock import MagicMock, AsyncMock
from src.strategy.multi_manager import MultiStrategyManager

class TestMultiStrategy:
    """测试多策略管理"""
    
    @pytest.fixture
    def manager(self):
        return MultiStrategyManager()
    
    def test_manager_initialization(self, manager):
        """测试管理器初始化"""
        assert manager.strategies == {}
        assert manager.results == {}
    
    def test_add_strategy(self, manager):
        """测试添加策略"""
        config = {
            "name": "sma_cross",
            "symbol": "BTCUSDT",
            "timeframe": "1h"
        }
        
        strategy_id = manager.add_strategy(config)
        assert strategy_id in manager.strategies
        assert manager.strategies[strategy_id].name == "sma_cross"
    
    def test_remove_strategy(self, manager):
        """测试移除策略"""
        config = {"name": "test", "symbol": "BTCUSDT"}
        strategy_id = manager.add_strategy(config)
        
        assert strategy_id in manager.strategies
        
        manager.remove_strategy(strategy_id)
        assert strategy_id not in manager.strategies
    
    def test_get_strategy(self, manager):
        """测试获取策略"""
        config = {"name": "test", "symbol": "BTCUSDT"}
        strategy_id = manager.add_strategy(config)
        
        strategy = manager.get_strategy(strategy_id)
        assert strategy is not None
        assert strategy.name == "test"
    
    def test_list_strategies(self, manager):
        """测试列出策略"""
        manager.add_strategy({"name": "s1", "symbol": "BTCUSDT"})
        manager.add_strategy({"name": "s2", "symbol": "ETHUSDT"})
        
        strategies = manager.list_strategies()
        assert len(strategies) == 2
    
    def test_update_strategy(self, manager):
        """测试更新策略"""
        config = {"name": "test", "symbol": "BTCUSDT"}
        strategy_id = manager.add_strategy(config)
        
        manager.update_strategy(strategy_id, {"enabled": False})
        assert manager.strategies[strategy_id].enabled == False
    
    @pytest.mark.asyncio
    async def test_run_all_strategies(self, manager):
        """测试并行运行所有策略"""
        # 添加模拟策略
        manager.add_strategy({"name": "s1", "symbol": "BTCUSDT"})
        manager.add_strategy({"name": "s2", "symbol": "ETHUSDT"})
        
        # 模拟执行函数
        async def mock_executor(strategy_id, config):
            await asyncio.sleep(0.1)
            return {"signal": "buy", "price": 50000.0}
        
        results = await manager.run_all(mock_executor)
        
        assert len(results) == 2
        assert all("signal" in r for r in results.values())
    
    @pytest.mark.asyncio
    async def test_run_single_strategy(self, manager):
        """测试运行单个策略"""
        config = {"name": "test", "symbol": "BTCUSDT"}
        strategy_id = manager.add_strategy(config)
        
        async def mock_executor(strategy_id, config):
            return {"signal": "sell", "price": 50000.0}
        
        result = await manager.run_single(strategy_id, mock_executor)
        assert result["signal"] == "sell"
    
    def test_get_results(self, manager):
        """测试获取结果"""
        config = {"name": "test", "symbol": "BTCUSDT"}
        strategy_id = manager.add_strategy(config)
        
        manager.results[strategy_id] = {"signal": "buy"}
        
        results = manager.get_results()
        assert strategy_id in results
    
    def test_clear_results(self, manager):
        """测试清除结果"""
        config = {"name": "test", "symbol": "BTCUSDT"}
        strategy_id = manager.add_strategy(config)
        
        manager.results[strategy_id] = {"signal": "buy"}
        
        manager.clear_results()
        assert len(manager.results) == 0
    
    def test_strategy_status(self, manager):
        """测试策略状态"""
        config = {"name": "test", "symbol": "BTCUSDT", "enabled": True}
        strategy_id = manager.add_strategy(config)
        
        status = manager.get_status(strategy_id)
        assert "name" in status
        assert "enabled" in status
        assert "last_run" in status
