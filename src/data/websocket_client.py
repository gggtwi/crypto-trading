import asyncio
import json
from typing import Callable, Dict, Any, Optional, List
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
        self._subscriptions: List[str] = []
        self.callbacks: Dict[str, List[Callable]] = {}
        self._running = False
    
    @property
    def ws_url(self) -> str:
        return self.BINANCE_WS_URL
    
    @property
    def running(self) -> bool:
        return self._running
    
    @property
    def subscriptions(self) -> List[str]:
        return self._subscriptions
    
    @property
    def is_connected(self) -> bool:
        return self._is_connected
    
    async def connect(self):
        """Connect to WebSocket."""
        try:
            self._ws = await websockets.connect(self.BINANCE_WS_URL)
            self._is_connected = True
            self._running = True
            
            # Resubscribe to existing subscriptions
            if self._subscriptions:
                await self._send_subscribe()
            
            # Start listening
            self._listen_task = asyncio.create_task(self._listen())
        except Exception as e:
            self._is_connected = False
            self._running = False
            raise
    
    async def disconnect(self):
        """Disconnect from WebSocket."""
        self._running = False
        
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
            self._running = False
    
    async def _handle_message(self, data: Dict[str, Any]):
        """Handle incoming WebSocket message."""
        # Handle event-style messages (with 'e' field)
        event_type = data.get("e", "")
        
        if event_type == "24hrTicker":
            parsed_data = {
                "symbol": data["s"],
                "price": float(data["c"]),
                "high": float(data["h"]),
                "low": float(data["l"]),
                "volume": float(data["v"]),
                "price_change": float(data["p"]),
                "price_change_percent": float(data["P"])
            }
            await self._trigger_callbacks("ticker", parsed_data)
            return
        
        elif event_type == "kline":
            k = data["k"]
            parsed_data = {
                "symbol": data["s"],
                "interval": k["i"],
                "open_time": k["t"],
                "close_time": k["T"],
                "open": float(k["o"]),
                "high": float(k["h"]),
                "low": float(k["l"]),
                "close": float(k["c"]),
                "volume": float(k["v"]),
                "is_closed": k["x"]
            }
            await self._trigger_callbacks("kline", parsed_data)
            return
        
        elif event_type == "depthUpdate":
            parsed_data = {
                "symbol": data.get("s", ""),
                "bids": data.get("b", []),
                "asks": data.get("a", [])
            }
            await self._trigger_callbacks("depth", parsed_data)
            return
        
        elif event_type == "aggTrade":
            parsed_data = {
                "symbol": data["s"],
                "price": float(data["p"]),
                "quantity": float(data["q"]),
                "trade_time": data["T"],
                "is_buyer_maker": data["m"]
            }
            await self._trigger_callbacks("trade", parsed_data)
            return
        
        # Handle stream-style messages (with 'stream' field)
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
    
    async def _trigger_callbacks(self, event_type: str, data: dict):
        """Trigger callbacks for an event type."""
        if event_type in self.callbacks:
            for callback in self.callbacks[event_type]:
                if asyncio.iscoroutinefunction(callback):
                    await callback(data)
                else:
                    callback(data)
    
    # New subscription methods without callback parameter
    def subscribe_ticker(self, symbol: str, callback: Callable = None):
        """Subscribe to ticker updates."""
        key = f"{symbol.lower()}@ticker"
        if key not in self._subscriptions:
            self._subscriptions.append(key)
        
        if callback:
            self._ticker_callbacks[symbol.upper()] = callback
        
        if self._is_connected:
            asyncio.create_task(self._send_subscribe())
    
    def subscribe_kline(self, symbol: str, interval: str = "1m", callback: Callable = None):
        """Subscribe to kline updates."""
        key = f"{symbol.lower()}@kline_{interval}"
        if key not in self._subscriptions:
            self._subscriptions.append(key)
        
        if callback:
            callback_key = f"{symbol.upper()}_{interval}"
            self._kline_callbacks[callback_key] = callback
        
        if self._is_connected:
            asyncio.create_task(self._send_subscribe())
    
    # Keep backward compatibility
    def subscribe_klines(self, symbol: str, interval: str, callback: Callable):
        """Subscribe to kline updates (backward compatible)."""
        self.subscribe_kline(symbol, interval, callback)
    
    def subscribe_depth(self, symbol: str):
        """Subscribe to depth data."""
        key = f"{symbol.lower()}@depth"
        if key not in self._subscriptions:
            self._subscriptions.append(key)
        
        if self._is_connected:
            asyncio.create_task(self._send_subscribe())
    
    def subscribe_agg_trade(self, symbol: str):
        """Subscribe to aggregated trade data."""
        key = f"{symbol.lower()}@aggTrade"
        if key not in self._subscriptions:
            self._subscriptions.append(key)
        
        if self._is_connected:
            asyncio.create_task(self._send_subscribe())
    
    def add_callback(self, event_type: str, callback: Callable):
        """Add a callback for an event type."""
        if event_type not in self.callbacks:
            self.callbacks[event_type] = []
        self.callbacks[event_type].append(callback)
    
    def remove_callback(self, event_type: str, callback: Callable):
        """Remove a callback for an event type."""
        if event_type in self.callbacks:
            self.callbacks[event_type] = [cb for cb in self.callbacks[event_type] if cb != callback]
    
    def get_subscriptions(self) -> List[str]:
        """Get current subscription list."""
        return self._subscriptions.copy()
    
    def unsubscribe(self, stream_name: str):
        """Unsubscribe from a stream."""
        if stream_name in self._subscriptions:
            self._subscriptions.remove(stream_name)
    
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
