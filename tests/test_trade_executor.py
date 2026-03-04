import pytest
from unittest.mock import Mock, patch
from src.trade.executor import TradeExecutor
from src.config import RiskControlConfig, Config
from src.data.binance_client import BinanceClient
from src.notify.feishu import FeishuNotifier


@pytest.fixture
def config():
    return Config(
        risk_control=RiskControlConfig(
            auto_execute_limit=200,
            confirmation_limit=1000,
            daily_limit=5000
        )
    )


@pytest.fixture
def mock_client():
    return Mock(spec=BinanceClient)


@pytest.fixture
def mock_notifier():
    return Mock(spec=FeishuNotifier)


def test_execute_paper_trade(config, mock_client, mock_notifier):
    """Test paper trade execution."""
    executor = TradeExecutor(config, mock_client, mock_notifier, paper=True)
    
    result = executor.execute(
        symbol="BTCUSDT",
        side="buy",
        amount=100.0
    )
    
    assert result["status"] == "success"
    assert result["mode"] == "paper"
    assert "trade_id" in result


def test_execute_real_trade_auto(config, mock_client, mock_notifier):
    """Test real trade auto-execution for small amounts."""
    mock_client.create_order.return_value = {
        "id": "order_123",
        "symbol": "BTCUSDT",
        "side": "buy",
        "amount": 100.0,
        "price": 50000.0
    }
    
    executor = TradeExecutor(config, mock_client, mock_notifier, paper=False)
    
    result = executor.execute(
        symbol="BTCUSDT",
        side="buy",
        amount=50.0  # Below auto_execute_limit
    )
    
    assert result["status"] == "success"
    assert result["mode"] == "live"
    assert result["requires_confirmation"] is False


def test_execute_real_trade_requires_confirmation(config, mock_client, mock_notifier):
    """Test real trade requires confirmation for large amounts."""
    executor = TradeExecutor(config, mock_client, mock_notifier, paper=False)
    
    result = executor.execute(
        symbol="BTCUSDT",
        side="buy",
        amount=500.0  # Above auto_execute_limit
    )
    
    assert result["status"] == "pending"
    assert result["requires_confirmation"] is True


def test_get_positions(config, mock_client, mock_notifier):
    """Test getting current positions."""
    executor = TradeExecutor(config, mock_client, mock_notifier, paper=True)
    
    # Execute some trades
    executor.execute("BTCUSDT", "buy", 100.0)
    
    positions = executor.get_positions()
    assert "BTCUSDT" in positions


def test_cancel_pending_trade(config, mock_client, mock_notifier):
    """Test cancelling a pending trade."""
    executor = TradeExecutor(config, mock_client, mock_notifier, paper=False)
    
    result = executor.execute("BTCUSDT", "buy", 500.0)
    trade_id = result["trade_id"]
    
    cancelled = executor.cancel_trade(trade_id)
    assert cancelled is True
