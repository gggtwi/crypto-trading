import pytest
import pandas as pd
from src.ta.patterns import CandlestickPatterns

@pytest.fixture
def sample_candles():
    return pd.DataFrame({
        "open":  [100, 102, 104, 103, 105, 106, 104, 108, 110, 109],
        "high":  [103, 105, 107, 106, 108, 109, 107, 111, 113, 112],
        "low":   [99,  101, 103, 102, 104, 105, 103, 107, 109, 108],
        "close": [102, 104, 103, 105, 107, 105, 108, 110, 109, 111]
    })

def test_patterns_detection(sample_candles):
    """Test pattern detection returns correct columns."""
    patterns = CandlestickPatterns()
    result = patterns.detect(sample_candles)
    
    assert "doji" in result.columns
    assert "hammer" in result.columns
    assert "shooting_star" in result.columns
    assert "engulfing_bullish" in result.columns
    assert "engulfing_bearish" in result.columns

def test_doji_detection():
    """Test Doji pattern detection."""
    patterns = CandlestickPatterns()
    
    # Create a doji candle (open ~= close)
    df = pd.DataFrame({
        "open":  [100, 100],
        "high":  [105, 105],
        "low":   [95,  95],
        "close": [100.5, 99.5]  # First is near-doji, second is doji
    })
    
    result = patterns.detect(df)
    # At least one should be detected as doji
    assert result["doji"].any()

def test_hammer_detection():
    """Test Hammer pattern detection."""
    patterns = CandlestickPatterns()
    
    # Create a hammer candle (long lower shadow, small body)
    df = pd.DataFrame({
        "open":  [100, 105],
        "high":  [106, 106],
        "low":   [90,  104],
        "close": [105, 105]
    })
    
    result = patterns.detect(df)
    assert result["hammer"].any()

def test_shooting_star_detection():
    """Test Shooting Star pattern detection."""
    patterns = CandlestickPatterns()
    
    # Create a shooting star (long upper shadow, small body)
    df = pd.DataFrame({
        "open":  [105, 100],
        "high":  [115, 110],
        "low":   [104, 99],
        "close": [104, 100]
    })
    
    result = patterns.detect(df)
    assert result["shooting_star"].any()

def test_pattern_output_shape(sample_candles):
    """Test that output has same length as input."""
    patterns = CandlestickPatterns()
    result = patterns.detect(sample_candles)
    
    assert len(result) == len(sample_candles)
