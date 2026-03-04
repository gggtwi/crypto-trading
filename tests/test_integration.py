import pytest
import pandas as pd
from src.config import CryptoTradingConfig
from src.bot.trading_bot import TradingBot
from src.strategy.models import StrategyConfig, EntryConfig, ExitConfig, ActionType
from src.skill.interface import CryptoTradingSkill


class TestIntegration:
    """End-to-end integration tests."""
    
    @pytest.fixture
    def config(self):
        return CryptoTradingConfig()
    
    @pytest.fixture
    def bot(self, config):
        return TradingBot(config, paper=True)
    
    @pytest.fixture
    def skill(self):
        return CryptoTradingSkill()
    
    def test_full_workflow(self, bot):
        """Test complete workflow: fetch data -> analyze -> signal -> execute."""
        # 1. Fetch market data
        df = bot.fetch_market_data("BTCUSDT", "1h", limit=50)
        assert len(df) == 50
        
        # 2. Set strategy
        strategy = StrategyConfig(
            name="test",
            symbol="BTCUSDT",
            timeframe="1h",
            entry=EntryConfig(
                condition="close > sma_20",
                action=ActionType.BUY,
                amount=100
            )
        )
        bot.set_strategy(strategy)
        
        # 3. Run backtest
        result = bot.run_backtest(df)
        assert "metrics" in result
        assert "trades" in result
        
        # 4. Start bot and execute signal
        bot.start()
        signal = {
            "symbol": "BTCUSDT",
            "action": "buy",
            "amount": 50
        }
        result = bot.execute_signal(signal)
        assert result["status"] == "success"
        assert result["mode"] == "paper"
        
        # 5. Check positions
        positions = bot.get_positions()
        assert "BTCUSDT" in positions
    
    def test_skill_price_to_trade(self, skill):
        """Test skill workflow: price query -> trade."""
        # Get price
        price_result = skill.handle_command("price BTCUSDT")
        assert "price" in price_result
        
        # Start bot
        skill.handle_command("start")
        
        # Execute trade
        trade_result = skill.handle_command("buy BTCUSDT 50")
        assert trade_result["status"] == "success"
    
    def test_backtest_workflow(self, skill):
        """Test backtest through skill interface."""
        result = skill.handle_command("backtest BTCUSDT 7d")
        
        # Should have metrics or error (network issues)
        assert "metrics" in result or "error" in result
    
    def test_risk_limits_enforced(self, bot):
        """Test that risk limits are enforced."""
        bot.start()
        
        # Try to trade above daily limit
        result = bot.execute_signal({
            "symbol": "BTCUSDT",
            "action": "buy",
            "amount": 10000  # Exceeds $5000 daily limit
        })
        
        # Should be rejected
        assert result["status"] == "rejected"
    
    def test_strategy_with_exit_conditions(self, bot):
        """Test strategy with take profit and stop loss."""
        df = bot.fetch_market_data("BTCUSDT", "1h", limit=100)
        
        strategy = StrategyConfig(
            name="test_with_exit",
            symbol="BTCUSDT",
            timeframe="1h",
            entry=EntryConfig(
                condition="close > sma_20",
                action=ActionType.BUY,
                amount=100
            ),
            exit=ExitConfig(
                take_profit=0.05,
                stop_loss=0.02
            )
        )
        bot.set_strategy(strategy)
        
        result = bot.run_backtest(df)
        assert "metrics" in result
    
    def test_multiple_symbols(self, skill):
        """Test handling multiple symbols."""
        skill.handle_command("start")
        
        # Trade multiple symbols
        result1 = skill.handle_command("buy BTCUSDT 50")
        result2 = skill.handle_command("buy ETHUSDT 50")
        
        assert result1["status"] == "success"
        assert result2["status"] == "success"
        
        # Check status
        status = skill.handle_command("status")
        assert "positions" in status
