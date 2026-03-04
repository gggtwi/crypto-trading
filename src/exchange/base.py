"""
Exchange Base - 交易所基类

定义交易所接口规范
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any


class ExchangeBase(ABC):
    """交易所基类"""
    
    @abstractmethod
    def get_name(self) -> str:
        """获取交易所名称"""
        pass
    
    @abstractmethod
    def get_ticker(self, symbol: str) -> Dict[str, Any]:
        """获取行情"""
        pass
    
    @abstractmethod
    def get_balance(self) -> Dict[str, Any]:
        """获取余额"""
        pass
    
    @abstractmethod
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        amount: float,
        price: Optional[float] = None
    ) -> Dict[str, Any]:
        """下单"""
        pass
    
    @abstractmethod
    def cancel_order(self, order_id: str, symbol: str) -> bool:
        """撤单"""
        pass
    
    @abstractmethod
    def get_order(self, order_id: str, symbol: str) -> Dict[str, Any]:
        """查询订单"""
        pass
    
    @abstractmethod
    def get_open_orders(self, symbol: Optional[str] = None) -> List[Dict]:
        """获取未完成订单"""
        pass
    
    @abstractmethod
    def get_klines(
        self,
        symbol: str,
        interval: str,
        limit: int = 100
    ) -> List[List]:
        """获取 K 线数据"""
        pass
    
    def supports_feature(self, feature: str) -> bool:
        """检查是否支持某功能"""
        return False
    
    def normalize_symbol(self, symbol: str) -> str:
        """标准化交易对名称"""
        return symbol.replace("-", "").replace("_", "").upper()
    
    def denormalize_symbol(self, symbol: str) -> str:
        """转换为交易所格式"""
        return symbol
    
    def is_valid_symbol(self, symbol: str) -> bool:
        """验证交易对"""
        return True
    
    def get_min_order_size(self, symbol: str) -> float:
        """获取最小订单量"""
        return 0.0
