import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from src.data.websocket_client import MarketDataStream
from src.strategy.engine import StrategyEngine

class TestRealtimeMonitor:
    """测试实时监控"""
    
    @pytest.fixture
    def stream(self):
        return MarketDataStream()
    
    def test_stream_initialization(self, stream):
        """测试流初始化"""
        assert stream.ws_url == "wss://stream.binance.com:9443/ws"
        assert stream.callbacks == {}
        assert stream.running == False
    
    def test_subscribe_ticker(self, stream):
        """测试订阅 ticker"""
        stream.subscribe_ticker("btcusdt")
        assert "btcusdt@ticker" in stream.subscriptions
    
    def test_subscribe_kline(self, stream):
        """测试订阅 K 线"""
        stream.subscribe_kline("btcusdt", "1m")
        assert "btcusdt@kline_1m" in stream.subscriptions
    
    def test_subscribe_depth(self, stream):
        """测试订阅深度"""
        stream.subscribe_depth("btcusdt")
        assert "btcusdt@depth" in stream.subscriptions
    
    def test_add_callback(self, stream):
        """测试添加回调"""
        callback = MagicMock()
        stream.add_callback("ticker", callback)
        assert "ticker" in stream.callbacks
        assert callback in stream.callbacks["ticker"]
    
    @pytest.mark.asyncio
    async def test_handle_message_ticker(self, stream):
        """测试处理 ticker 消息"""
        message = {
            "e": "24hrTicker",
            "s": "BTCUSDT",
            "c": "50000.00",
            "h": "51000.00",
            "l": "49000.00",
            "v": "1000",
            "p": "500.00",
            "P": "1.0"
        }
        
        callback = AsyncMock()
        stream.add_callback("ticker", callback)
        
        await stream._handle_message(message)
        
        callback.assert_called_once()
        call_data = callback.call_args[0][0]
        assert call_data["symbol"] == "BTCUSDT"
        assert call_data["price"] == 50000.0
    
    @pytest.mark.asyncio
    async def test_handle_message_kline(self, stream):
        """测试处理 K 线消息"""
        message = {
            "e": "kline",
            "s": "BTCUSDT",
            "k": {
                "t": 1234567890000,
                "T": 1234567949999,
                "i": "1m",
                "o": "49900.00",
                "c": "50000.00",
                "h": "50100.00",
                "l": "49800.00",
                "v": "100",
                "x": False
            }
        }
        
        callback = AsyncMock()
        stream.add_callback("kline", callback)
        
        await stream._handle_message(message)
        
        callback.assert_called_once()
        call_data = callback.call_args[0][0]
        assert call_data["symbol"] == "BTCUSDT"
        assert call_data["interval"] == "1m"
        assert call_data["close"] == 50000.0
    
    def test_get_subscriptions(self, stream):
        """测试获取订阅列表"""
        stream.subscribe_ticker("btcusdt")
        stream.subscribe_kline("ethusdt", "5m")
        
        subs = stream.get_subscriptions()
        assert len(subs) == 2
        assert "btcusdt@ticker" in subs
        assert "ethusdt@kline_5m" in subs
    
    def test_unsubscribe(self, stream):
        """测试取消订阅"""
        stream.subscribe_ticker("btcusdt")
        assert "btcusdt@ticker" in stream.subscriptions
        
        stream.unsubscribe("btcusdt@ticker")
        assert "btcusdt@ticker" not in stream.subscriptions
