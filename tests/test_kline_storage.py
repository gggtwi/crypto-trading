import pytest
import pandas as pd
from src.data.kline_storage import KlineStorage

@pytest.fixture
def storage(tmp_path):
    return KlineStorage(str(tmp_path / "klines"))

def test_save_and_load_klines(storage):
    """Test saving and loading klines."""
    klines = pd.DataFrame({
        "timestamp": [1000, 2000, 3000],
        "open": [100.0, 101.0, 102.0],
        "high": [105.0, 106.0, 107.0],
        "low": [95.0, 96.0, 97.0],
        "close": [103.0, 104.0, 105.0],
        "volume": [1000.0, 1100.0, 1200.0]
    })
    
    storage.save_klines("BTCUSDT", "1h", klines)
    
    loaded = storage.load_klines("BTCUSDT", "1h")
    assert len(loaded) == 3
    assert list(loaded["close"]) == [103.0, 104.0, 105.0]

def test_append_klines(storage):
    """Test appending klines to existing file."""
    klines1 = pd.DataFrame({
        "timestamp": [1000, 2000],
        "open": [100.0, 101.0],
        "high": [105.0, 106.0],
        "low": [95.0, 96.0],
        "close": [103.0, 104.0],
        "volume": [1000.0, 1100.0]
    })
    
    klines2 = pd.DataFrame({
        "timestamp": [3000],
        "open": [102.0],
        "high": [107.0],
        "low": [97.0],
        "close": [105.0],
        "volume": [1200.0]
    })
    
    storage.save_klines("BTCUSDT", "1h", klines1)
    storage.append_klines("BTCUSDT", "1h", klines2)
    
    loaded = storage.load_klines("BTCUSDT", "1h")
    assert len(loaded) == 3

def test_get_latest_timestamp(storage):
    """Test getting latest timestamp."""
    klines = pd.DataFrame({
        "timestamp": [1000, 2000, 3000],
        "open": [100.0, 101.0, 102.0],
        "high": [105.0, 106.0, 107.0],
        "low": [95.0, 96.0, 97.0],
        "close": [103.0, 104.0, 105.0],
        "volume": [1000.0, 1100.0, 1200.0]
    })
    
    storage.save_klines("BTCUSDT", "1h", klines)
    
    latest = storage.get_latest_timestamp("BTCUSDT", "1h")
    assert latest == 3000

def test_get_symbols(storage):
    """Test getting list of symbols with stored data."""
    klines = pd.DataFrame({
        "timestamp": [1000],
        "open": [100.0],
        "high": [105.0],
        "low": [95.0],
        "close": [103.0],
        "volume": [1000.0]
    })
    
    storage.save_klines("BTCUSDT", "1h", klines)
    storage.save_klines("ETHUSDT", "1h", klines)
    
    symbols = storage.get_symbols()
    assert "BTCUSDT" in symbols
    assert "ETHUSDT" in symbols
