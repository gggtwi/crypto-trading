import ccxt
from typing import Optional, List, Dict, Any
from datetime import datetime

class BinanceClient:
    """Binance exchange client using CCXT."""
    
    def __init__(self, api_key: str = None, api_secret: str = None, testnet: bool = True):
        self.exchange = ccxt.binance({
            "apiKey": api_key,
            "secret": api_secret,
            "enableRateLimit": True,
            "options": {
                "defaultType": "spot"
            }
        })
        
        if testnet:
            self.exchange.set_sandbox_mode(True)
        
        self.testnet = testnet
        self._markets_loaded = False
    
    def get_exchange_info(self) -> Dict[str, Any]:
        """Get exchange information (markets)."""
        if not self._markets_loaded:
            self.exchange.load_markets()
            self._markets_loaded = True
        return self.exchange.markets
    
    def get_ticker_price(self, symbol: str) -> Dict[str, Any]:
        """Get current price for a symbol."""
        ticker = self.exchange.fetch_ticker(symbol)
        return {
            "symbol": symbol,
            "price": str(ticker["last"]),
            "bid": str(ticker["bid"]),
            "ask": str(ticker["ask"]),
            "timestamp": ticker["timestamp"]
        }
    
    def get_klines(self, symbol: str, timeframe: str = "1h", 
                   limit: int = 100, since: Optional[int] = None) -> List[List]:
        """Get candlestick data (OHLCV)."""
        ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, since=since, limit=limit)
        return ohlcv
    
    def get_orderbook(self, symbol: str, limit: int = 20) -> Dict[str, Any]:
        """Get order book."""
        orderbook = self.exchange.fetch_order_book(symbol, limit)
        return {
            "symbol": symbol,
            "bids": orderbook["bids"],
            "asks": orderbook["asks"],
            "timestamp": orderbook["timestamp"]
        }
    
    def get_balance(self) -> Dict[str, Any]:
        """Get account balance (requires API key)."""
        if not self.exchange.apiKey:
            raise ValueError("API key required for balance")
        return self.exchange.fetch_balance()
    
    def create_order(self, symbol: str, side: str, order_type: str,
                     amount: float, price: Optional[float] = None) -> Dict[str, Any]:
        """Create an order (requires API key)."""
        if not self.exchange.apiKey:
            raise ValueError("API key required for trading")
        
        return self.exchange.create_order(
            symbol=symbol,
            type=order_type,
            side=side,
            amount=amount,
            price=price
        )
