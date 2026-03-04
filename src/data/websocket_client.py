import asyncio
import json
from typing import Callable, Dict, Any, Optional
import websockets

class MarketDataStream:
    """WebSocket client for real-time market data."""
    
    BINANCE_WS_URL = "wss://stream.binance.com:9443/ws"
    
    def __init__(self):
        self._ws: Optional[websockets.WebSocketClientProtocol] = None
        self._is_connected = False
        self._ticker_callbacks: Dict[str, Callable] = {}
        self._kline_callbacks: Dict[str, Callable] = {}
        self._listen_task: Optional[asyncio.Task] = None
        self._subscriptions = []
    
    @property
    def is_connected(self) -> bool:
        return self._is_connected
    
    async def connect(self):
        """Connect to WebSocket."""
        try:
            self._ws = await websockets.connect(self.BINANCE_WS_URL)
            self._is_connected = True
            
            # Resubscribe to existing subscriptions
            if self._subscriptions:
                await self._send_subscribe()
            
            # Start listening
            self._listen_task = asyncio.create_task(self._listen())
        except Exception as e:
            self._is_connected = False
            raise
    
    async def disconnect(self):
        """Disconnect from WebSocket."""
        if self._listen_task:
            self._listen_task.cancel()
            try:
                await self._listen_task
            except asyncio.CancelledError:
                pass
        
        if self._ws:
            await self._ws.close()
        
        self._is_connected = False
        self._ws = None
    
    async def _listen(self):
        """Listen for incoming messages."""
        try:
            async for message in self._ws:
                data = json.loads(message)
                await self._handle_message(data)
        except asyncio.CancelledError:
            pass
        except Exception:
            # Connection lost, could implement reconnect here
            self._is_connected = False
    
    async def _handle_message(self, data: Dict[str, Any]):
        """Handle incoming WebSocket message."""
        stream = data.get("stream", "")
        
        if "@ticker" in stream:
            symbol = stream.split("@")[0].upper()
            if symbol in self._ticker_callbacks:
                callback = self._ticker_callbacks[symbol]
                if asyncio.iscoroutinefunction(callback):
                    await callback(data)
                else:
                    callback(data)
        
        elif "@kline" in stream:
            parts = stream.split("@")
            symbol = parts[0].upper()
            interval = parts[1].replace("kline_", "")
            key = f"{symbol}_{interval}"
            
            if key in self._kline_callbacks:
                callback = self._kline_callbacks[key]
                if asyncio.iscoroutinefunction(callback):
                    await callback(data)
                else:
                    callback(data)
    
    def subscribe_ticker(self, symbol: str, callback: Callable):
        """Subscribe to ticker updates."""
        self._ticker_callbacks[symbol.upper()] = callback
        stream = f"{symbol.lower()}@ticker"
        self._subscriptions.append(stream)
        
        if self._is_connected:
            asyncio.create_task(self._send_subscribe())
    
    def subscribe_klines(self, symbol: str, interval: str, callback: Callable):
        """Subscribe to kline updates."""
        key = f"{symbol.upper()}_{interval}"
        self._kline_callbacks[key] = callback
        stream = f"{symbol.lower()}@kline_{interval}"
        self._subscriptions.append(stream)
        
        if self._is_connected:
            asyncio.create_task(self._send_subscribe())
    
    async def _send_subscribe(self):
        """Send subscription message."""
        if not self._ws or not self._subscriptions:
            return
        
        msg = {
            "method": "SUBSCRIBE",
            "params": self._subscriptions,
            "id": 1
        }
        await self._ws.send(json.dumps(msg))
