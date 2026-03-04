import pytest
import pandas as pd
import numpy as np
from src.ta.indicators import TechnicalIndicators

@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "close": [100, 102, 104, 103, 105, 107, 106, 108, 110, 109,
                  111, 113, 112, 114, 116, 115, 117, 119, 118, 120],
        "high": [102, 104, 106, 105, 107, 109, 108, 110, 112, 111,
                 113, 115, 114, 116, 118, 117, 119, 121, 120, 122],
        "low": [98, 100, 102, 101, 103, 105, 104, 106, 108, 107,
                109, 111, 110, 112, 114, 113, 115, 117, 116, 118],
        "volume": [1000] * 20
    })

def test_sma(sample_data):
    """Test Simple Moving Average."""
    sma = TechnicalIndicators.sma(sample_data["close"], period=5)
    assert len(sma) == len(sample_data)
    # SMA should not be NaN for valid data
    assert not pd.isna(sma.iloc[-1])

def test_ema(sample_data):
    """Test Exponential Moving Average."""
    ema = TechnicalIndicators.ema(sample_data["close"], period=5)
    assert len(ema) == len(sample_data)

def test_rsi(sample_data):
    """Test RSI indicator."""
    rsi = TechnicalIndicators.rsi(sample_data["close"], period=14)
    assert len(rsi) == len(sample_data)
    # RSI should be between 0 and 100
    assert 0 <= rsi.iloc[-1] <= 100

def test_macd(sample_data):
    """Test MACD indicator."""
    macd, signal, hist = TechnicalIndicators.macd(sample_data["close"])
    assert len(macd) == len(sample_data)
    assert len(signal) == len(sample_data)
    assert len(hist) == len(sample_data)

def test_bollinger_bands(sample_data):
    """Test Bollinger Bands."""
    upper, middle, lower = TechnicalIndicators.bollinger_bands(sample_data["close"])
    assert len(upper) == len(sample_data)
    # Upper should be >= middle >= lower (where not NaN)
    valid_idx = ~pd.isna(upper)
    assert (upper[valid_idx] >= middle[valid_idx]).all()

def test_obv(sample_data):
    """Test On-Balance Volume."""
    obv = TechnicalIndicators.obv(sample_data["close"], sample_data["volume"])
    assert len(obv) == len(sample_data)

def test_vwap(sample_data):
    """Test VWAP."""
    vwap = TechnicalIndicators.vwap(
        sample_data["high"], 
        sample_data["low"], 
        sample_data["close"], 
        sample_data["volume"]
    )
    assert len(vwap) == len(sample_data)

def test_atr(sample_data):
    """Test Average True Range."""
    atr = TechnicalIndicators.atr(
        sample_data["high"],
        sample_data["low"],
        sample_data["close"],
        period=14
    )
    assert len(atr) == len(sample_data)
