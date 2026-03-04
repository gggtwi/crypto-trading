"""
Exchange Factory - 交易所工厂

用于创建交易所实例
"""

from typing import Dict, Any, Optional
from .base import ExchangeBase
from .binance import BinanceExchange
from .okx import OKXExchange


class ExchangeFactory:
    """交易所工厂"""
    
    _exchanges = {
        "binance": BinanceExchange,
        "okx": OKXExchange
    }
    
    @classmethod
    def create(
        cls,
        exchange_name: str,
        api_key: str,
        api_secret: str,
        **kwargs
    ) -> ExchangeBase:
        """创建交易所实例"""
        exchange_class = cls._exchanges.get(exchange_name.lower())
        
        if not exchange_class:
            raise ValueError(f"Unsupported exchange: {exchange_name}")
        
        return exchange_class(
            api_key=api_key,
            api_secret=api_secret,
            **kwargs
        )
    
    @classmethod
    def list_supported(cls) -> list:
        """列出支持的交易所"""
        return list(cls._exchanges.keys())
    
    @classmethod
    def register(cls, name: str, exchange_class: type):
        """注册新交易所"""
        cls._exchanges[name.lower()] = exchange_class
