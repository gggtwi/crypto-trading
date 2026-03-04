import pytest
from src.strategy.dsl_parser import DSLParser
from src.strategy.models import StrategyConfig, ActionType

def test_parse_simple_strategy():
    """Test parsing a simple strategy config."""
    config_yaml = """
name: ma_cross
symbol: BTCUSDT
timeframe: 1h
entry:
  condition: "ema_12 > ema_26 and rsi < 70"
  action: buy
  amount: 100
exit:
  take_profit: 0.05
  stop_loss: 0.02
"""
    parser = DSLParser()
    strategy = parser.parse(config_yaml)
    
    assert strategy.name == "ma_cross"
    assert strategy.symbol == "BTCUSDT"
    assert strategy.timeframe == "1h"
    assert strategy.entry.action == ActionType.BUY
    assert strategy.entry.amount == 100
    assert strategy.exit.take_profit == 0.05

def test_parse_invalid_timeframe():
    """Test that invalid timeframe raises error."""
    config_yaml = """
name: test
symbol: BTCUSDT
timeframe: 2h
entry:
  condition: "close > sma_20"
  action: buy
  amount: 100
"""
    parser = DSLParser()
    with pytest.raises(ValueError):
        parser.parse(config_yaml)

def test_parse_missing_required():
    """Test that missing required fields raise error."""
    parser = DSLParser()
    with pytest.raises(Exception):
        parser.parse("name: test")

def test_validate_condition():
    """Test condition validation for safety."""
    parser = DSLParser()
    
    # Safe conditions
    assert parser.validate_condition("close > sma_20") is True
    assert parser.validate_condition("rsi < 70 and ema_12 > ema_26") is True
    
    # Unsafe conditions
    assert parser.validate_condition("import os") is False
    assert parser.validate_condition("exec('code')") is False
    assert parser.validate_condition("__import__('os')") is False
