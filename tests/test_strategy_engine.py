import pytest
import pandas as pd
from src.strategy.engine import StrategyEngine
from src.strategy.models import StrategyConfig, EntryConfig, ActionType
from src.ta.indicators import TechnicalIndicators

@pytest.fixture
def sample_klines():
    return pd.DataFrame({
        "timestamp": range(100, 120),
        "open": [100 + i for i in range(20)],
        "high": [102 + i for i in range(20)],
        "low": [98 + i for i in range(20)],
        "close": [101 + i for i in range(20)],
        "volume": [1000] * 20
    })

@pytest.fixture
def simple_strategy():
    return StrategyConfig(
        name="test",
        symbol="BTCUSDT",
        timeframe="1h",
        entry=EntryConfig(
            condition="close > sma_10",
            action=ActionType.BUY,
            amount=100
        )
    )

def test_prepare_indicators(sample_klines):
    """Test indicator preparation."""
    engine = StrategyEngine()
    df = engine.prepare_indicators(sample_klines)
    
    assert "sma_10" in df.columns
    assert "sma_20" in df.columns
    assert "ema_12" in df.columns
    assert "rsi_14" in df.columns

def test_evaluate_condition(sample_klines, simple_strategy):
    """Test condition evaluation."""
    engine = StrategyEngine()
    df = engine.prepare_indicators(sample_klines)
    
    result = engine.evaluate_condition(simple_strategy.entry.condition, df.iloc[-1])
    # Price is increasing, should be above SMA
    assert result is True

def test_generate_signal(sample_klines, simple_strategy):
    """Test signal generation."""
    engine = StrategyEngine()
    signal = engine.generate_signal(simple_strategy, sample_klines)
    
    assert signal is not None
    assert signal["symbol"] == "BTCUSDT"
    assert signal["action"] == "buy"
    assert signal["amount"] == 100

def test_generate_signal_no_trigger(sample_klines):
    """Test signal not triggered when condition is false."""
    strategy = StrategyConfig(
        name="test",
        symbol="BTCUSDT",
        timeframe="1h",
        entry=EntryConfig(
            condition="close < sma_10",  # False condition
            action=ActionType.BUY,
            amount=100
        )
    )
    
    engine = StrategyEngine()
    signal = engine.generate_signal(strategy, sample_klines)
    
    # With uptrend data, close > sma_10, so close < sma_10 should be False
    assert signal is None
