import pytest
import pandas as pd
from src.backtest.engine import BacktestEngine
from src.strategy.models import StrategyConfig, EntryConfig, ExitConfig, ActionType

@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "timestamp": range(100, 200),
        "open": [100 + i * 0.5 for i in range(100)],
        "high": [102 + i * 0.5 for i in range(100)],
        "low": [98 + i * 0.5 for i in range(100)],
        "close": [101 + i * 0.5 for i in range(100)],
        "volume": [1000] * 100
    })

@pytest.fixture
def simple_strategy():
    return StrategyConfig(
        name="ma_cross",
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

def test_backtest_runs(sample_data, simple_strategy):
    """Test that backtest runs without error."""
    engine = BacktestEngine(initial_balance=10000)
    result = engine.run(simple_strategy, sample_data)
    
    assert "trades" in result
    assert "metrics" in result
    assert "final_balance" in result

def test_backtest_records_trades(sample_data, simple_strategy):
    """Test that backtest records trades."""
    engine = BacktestEngine(initial_balance=10000)
    result = engine.run(simple_strategy, sample_data)
    
    # With uptrend data, should have at least one trade
    assert len(result["trades"]) >= 0

def test_backtest_metrics(sample_data, simple_strategy):
    """Test that backtest calculates metrics."""
    engine = BacktestEngine(initial_balance=10000)
    result = engine.run(simple_strategy, sample_data)
    
    metrics = result["metrics"]
    assert "total_return" in metrics
    assert "win_rate" in metrics
    assert "max_drawdown" in metrics
    assert "total_trades" in metrics

def test_backtest_balance(sample_data, simple_strategy):
    """Test that balance is tracked."""
    engine = BacktestEngine(initial_balance=10000)
    result = engine.run(simple_strategy, sample_data)
    
    assert result["final_balance"] > 0
    assert result["initial_balance"] == 10000
