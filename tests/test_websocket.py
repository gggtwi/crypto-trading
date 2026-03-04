import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from src.data.websocket_client import MarketDataStream

@pytest.mark.asyncio
async def test_websocket_connect():
    """Test WebSocket connection."""
    stream = MarketDataStream()
    
    with patch('websockets.connect', new_callable=AsyncMock) as mock_connect:
        mock_ws = AsyncMock()
        mock_connect.return_value = mock_ws
        
        # Should not crash
        await stream.connect()
        assert stream.is_connected
        
        await stream.disconnect()
        assert not stream.is_connected

@pytest.mark.asyncio
async def test_subscribe_ticker():
    """Test subscribing to ticker updates."""
    stream = MarketDataStream()
    received_data = []
    
    def on_ticker(data):
        received_data.append(data)
    
    with patch('websockets.connect', new_callable=AsyncMock) as mock_connect:
        mock_ws = AsyncMock()
        mock_connect.return_value = mock_ws
        
        await stream.connect()
        stream.subscribe_ticker("BTCUSDT", on_ticker)
        
        # Verify subscription was added
        assert len(stream._subscriptions) > 0
        
        await stream.disconnect()
        # Just verify no crash

@pytest.mark.asyncio
async def test_subscribe_klines():
    """Test subscribing to kline updates."""
    stream = MarketDataStream()
    received_data = []
    
    def on_kline(data):
        received_data.append(data)
    
    with patch('websockets.connect', new_callable=AsyncMock) as mock_connect:
        mock_ws = AsyncMock()
        mock_connect.return_value = mock_ws
        
        await stream.connect()
        stream.subscribe_klines("BTCUSDT", "1m", on_kline)
        
        # Verify subscription was added
        assert len(stream._subscriptions) > 0
        
        await stream.disconnect()

@pytest.mark.asyncio
async def test_reconnect():
    """Test automatic reconnection."""
    stream = MarketDataStream()
    
    with patch('websockets.connect', new_callable=AsyncMock) as mock_connect:
        mock_ws = AsyncMock()
        mock_connect.return_value = mock_ws
        
        await stream.connect()
        await stream.disconnect()
        
        # Should be able to reconnect
        await stream.connect()
        assert stream.is_connected
        
        await stream.disconnect()

@pytest.mark.asyncio
async def test_callbacks_registered():
    """Test that callbacks are properly registered."""
    stream = MarketDataStream()
    
    def dummy_callback(data):
        pass
    
    with patch('websockets.connect', new_callable=AsyncMock) as mock_connect:
        mock_ws = AsyncMock()
        mock_connect.return_value = mock_ws
        
        await stream.connect()
        stream.subscribe_ticker("BTCUSDT", dummy_callback)
        stream.subscribe_klines("ETHUSDT", "1m", dummy_callback)
        
        assert "BTCUSDT" in stream._ticker_callbacks
        assert "ETHUSDT_1m" in stream._kline_callbacks
        
        await stream.disconnect()

@pytest.mark.asyncio
async def test_handle_ticker_message():
    """Test handling ticker messages."""
    stream = MarketDataStream()
    received_data = []
    
    def on_ticker(data):
        received_data.append(data)
    
    stream._ticker_callbacks["BTCUSDT"] = on_ticker
    
    # Simulate a ticker message
    test_data = {
        "stream": "btcusdt@ticker",
        "data": {"symbol": "BTCUSDT", "price": "50000"}
    }
    
    await stream._handle_message(test_data)
    
    assert len(received_data) == 1
    assert received_data[0] == test_data

@pytest.mark.asyncio
async def test_handle_kline_message():
    """Test handling kline messages."""
    stream = MarketDataStream()
    received_data = []
    
    def on_kline(data):
        received_data.append(data)
    
    stream._kline_callbacks["ETHUSDT_1m"] = on_kline
    
    # Simulate a kline message
    test_data = {
        "stream": "ethusdt@kline_1m",
        "data": {"symbol": "ETHUSDT", "interval": "1m"}
    }
    
    await stream._handle_message(test_data)
    
    assert len(received_data) == 1
    assert received_data[0] == test_data
