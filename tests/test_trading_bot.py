import pytest
from unittest.mock import Mock, patch, MagicMock
from src.bot.trading_bot import TradingBot
from src.config import CryptoTradingConfig


@pytest.fixture
def config():
    return CryptoTradingConfig()


@pytest.fixture
def mock_components():
    return {
        "binance_client": Mock(),
        "notifier": Mock(),
        "storage": Mock(),
    }


def test_bot_initialization(config, mock_components):
    """Test bot initializes correctly."""
    bot = TradingBot(config)
    
    assert bot.config == config
    assert bot.paper_mode is True  # Default to paper


def test_bot_load_strategy(config):
    """Test loading strategy from file."""
    bot = TradingBot(config)
    
    # Should not crash
    bot.load_strategy("strategies/simple_ma.yaml")


def test_bot_start_stop(config, mock_components):
    """Test starting and stopping bot."""
    bot = TradingBot(config, paper=True)
    
    bot.start()
    assert bot.is_running
    
    bot.stop()
    assert not bot.is_running


def test_bot_get_status(config):
    """Test getting bot status."""
    bot = TradingBot(config, paper=True)
    
    status = bot.get_status()
    
    assert "is_running" in status
    assert "paper_mode" in status
    assert "positions" in status
    assert "daily_pnl" in status


def test_bot_execute_signal(config, mock_components):
    """Test executing a trading signal."""
    bot = TradingBot(config, paper=True)
    
    signal = {
        "symbol": "BTCUSDT",
        "action": "buy",
        "amount": 100.0
    }
    
    result = bot.execute_signal(signal)
    
    assert result["status"] in ["success", "rejected", "pending"]


def test_bot_paper_mode(config):
    """Test paper trading mode."""
    bot = TradingBot(config, paper=True)
    
    assert bot.paper_mode is True
    assert bot.executor.paper is True
