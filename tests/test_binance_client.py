import pytest
from src.data.binance_client import BinanceClient

@pytest.fixture
def client():
    return BinanceClient(testnet=True)

def test_get_exchange_info(client):
    """Test getting exchange info."""
    info = client.get_exchange_info()
    assert info is not None
    assert len(info) > 0  # Should have markets

def test_get_ticker_price(client):
    """Test getting current price."""
    price = client.get_ticker_price("BTCUSDT")
    assert "symbol" in price
    assert "price" in price
    assert float(price["price"]) > 0

def test_get_klines(client):
    """Test getting klines."""
    klines = client.get_klines("BTCUSDT", "1h", limit=10)
    assert len(klines) == 10
    # CCXT returns OHLCV format: [timestamp, open, high, low, close, volume]
    assert len(klines[0]) >= 6

def test_get_orderbook(client):
    """Test getting order book."""
    orderbook = client.get_orderbook("BTCUSDT", limit=5)
    assert "bids" in orderbook
    assert "asks" in orderbook
    assert len(orderbook["bids"]) > 0
