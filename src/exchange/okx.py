"""
OKX Exchange - OKX 交易所实现

支持:
- 现货交易
- 合约交易
- 杠杆交易
"""

from typing import Dict, List, Optional, Any
from .base import ExchangeBase


class OKXExchange(ExchangeBase):
    """OKX 交易所"""
    
    def __init__(
        self,
        api_key: str,
        api_secret: str,
        passphrase: str,
        testnet: bool = False
    ):
        self.api_key = api_key
        self.api_secret = api_secret
        self.passphrase = passphrase
        self.testnet = testnet
        
        # API 基础 URL
        self.base_url = (
            "https://www.okx.com" if not testnet
            else "https://www.okx.com"  # OKX testnet
        )
        
        # 支持的功能
        self._features = {
            "spot": True,
            "futures": True,
            "margin": True,
            "websocket": True
        }
        
        # 最小订单量
        self._min_sizes = {
            "BTC-USDT": 0.0001,
            "ETH-USDT": 0.001,
            "default": 0.01
        }
    
    def get_name(self) -> str:
        """获取交易所名称"""
        return "okx"
    
    def supports_feature(self, feature: str) -> bool:
        """检查功能支持"""
        return self._features.get(feature, False)
    
    def normalize_symbol(self, symbol: str) -> str:
        """标准化交易对 (OKX: BTC-USDT -> BTCUSDT)"""
        return symbol.replace("-", "").upper()
    
    def denormalize_symbol(self, symbol: str) -> str:
        """转换为 OKX 格式 (BTCUSDT -> BTC-USDT)"""
        # 假设都是 USDT 交易对
        if "-" not in symbol and len(symbol) > 4:
            base = symbol[:-4]
            quote = symbol[-4:]
            return f"{base}-{quote}"
        return symbol
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict:
        """发送 API 请求（模拟）"""
        # 实际实现需要签名和 HTTP 请求
        return {"code": "0", "data": []}
    
    def get_ticker(self, symbol: str) -> Dict[str, Any]:
        """获取行情"""
        result = self._make_request("GET", f"/api/v5/market/ticker?instId={symbol}")
        data = result.get("data", [])
        if data:
            item = data[0]
            return {
                "symbol": self.normalize_symbol(symbol),
                "last": float(item.get("last", 0)),
                "bid": float(item.get("bidPx", 0)),
                "ask": float(item.get("askPx", 0)),
                "volume_24h": float(item.get("vol24h", 0))
            }
        return {
            "symbol": self.normalize_symbol(symbol),
            "last": 0.0,
            "bid": 0.0,
            "ask": 0.0,
            "volume_24h": 0.0
        }
    
    def get_balance(self) -> Dict[str, Any]:
        """获取余额"""
        result = self._make_request("GET", "/api/v5/account/balance")
        data = result.get("data", [])
        if data:
            balance_data = data[0].get("details", [])
            balance = {}
            for item in balance_data:
                ccy = item.get("ccy")
                if ccy:
                    balance[ccy] = {
                        "total": float(item.get("bal", 0)),
                        "available": float(item.get("availBal", 0))
                    }
            return balance
        return {}
    
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        amount: float,
        price: Optional[float] = None
    ) -> Dict[str, Any]:
        """下单"""
        # 模拟实现
        return {
            "order_id": "mock_order_id",
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "amount": amount,
            "price": price,
            "status": "open"
        }
    
    def cancel_order(self, order_id: str, symbol: str) -> bool:
        """撤单"""
        return True
    
    def get_order(self, order_id: str, symbol: str) -> Dict[str, Any]:
        """查询订单"""
        return {
            "order_id": order_id,
            "symbol": symbol,
            "status": "open"
        }
    
    def get_open_orders(self, symbol: Optional[str] = None) -> List[Dict]:
        """获取未完成订单"""
        return []
    
    def get_klines(
        self,
        symbol: str,
        interval: str,
        limit: int = 100
    ) -> List[List]:
        """获取 K 线数据"""
        return []
    
    def parse_order_status(self, status: str) -> str:
        """解析订单状态"""
        status_map = {
            "live": "open",
            "partially_filled": "partial",
            "filled": "filled",
            "canceled": "cancelled"
        }
        return status_map.get(status, "unknown")
    
    def get_order_params(
        self,
        symbol: str,
        side: str,
        order_type: str,
        amount: float,
        price: Optional[float] = None
    ) -> Dict[str, Any]:
        """构建订单参数"""
        params = {
            "instId": symbol,
            "tdMode": "cash",  # 现货模式
            "side": side,
            "ordType": order_type,
            "sz": str(amount)
        }
        
        if order_type == "limit" and price:
            params["px"] = str(price)
        
        return params
    
    def is_valid_symbol(self, symbol: str) -> bool:
        """验证交易对"""
        # 常见 OKX 交易对
        valid_symbols = {
            "BTC-USDT", "ETH-USDT", "BNB-USDT",
            "SOL-USDT", "XRP-USDT", "DOGE-USDT"
        }
        return symbol in valid_symbols or "-" in symbol
    
    def get_min_order_size(self, symbol: str) -> float:
        """获取最小订单量"""
        return self._min_sizes.get(symbol, self._min_sizes["default"])
