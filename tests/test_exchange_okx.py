import pytest
from unittest.mock import Mock, patch
from src.exchange.okx import OKXExchange
from src.exchange.base import ExchangeBase


class TestOKXExchange:
    """测试 OKX 交易所"""
    
    @pytest.fixture
    def exchange(self):
        return OKXExchange(
            api_key="test_key",
            api_secret="test_secret",
            passphrase="test_pass"
        )
    
    def test_exchange_initialization(self, exchange):
        """测试交易所初始化"""
        assert exchange.api_key == "test_key"
        assert exchange.api_secret == "test_secret"
    
    def test_get_name(self, exchange):
        """测试获取交易所名称"""
        assert exchange.get_name() == "okx"
    
    def test_supports_feature(self, exchange):
        """测试功能支持检查"""
        assert exchange.supports_feature("spot") == True
        assert exchange.supports_feature("futures") == True
        assert exchange.supports_feature("margin") == True
    
    def test_normalize_symbol(self, exchange):
        """测试交易对标准化"""
        # OKX 格式: BTC-USDT
        assert exchange.normalize_symbol("BTC-USDT") == "BTCUSDT"
        assert exchange.denormalize_symbol("BTCUSDT") == "BTC-USDT"
    
    @patch('src.exchange.okx.OKXExchange._make_request')
    def test_get_ticker(self, mock_request, exchange):
        """测试获取行情"""
        mock_request.return_value = {
            "code": "0",
            "data": [{
                "instId": "BTC-USDT",
                "last": "50000.0",
                "bidPx": "49999.0",
                "askPx": "50001.0",
                "vol24h": "1000"
            }]
        }
        
        ticker = exchange.get_ticker("BTC-USDT")
        
        assert ticker["symbol"] == "BTCUSDT"
        assert ticker["last"] == 50000.0
    
    @patch('src.exchange.okx.OKXExchange._make_request')
    def test_get_balance(self, mock_request, exchange):
        """测试获取余额"""
        mock_request.return_value = {
            "code": "0",
            "data": [{
                "details": [
                    {"ccy": "USDT", "bal": "10000.0", "availBal": "8000.0"},
                    {"ccy": "BTC", "bal": "0.5", "availBal": "0.4"}
                ]
            }]
        }
        
        balance = exchange.get_balance()
        
        assert "USDT" in balance
        assert balance["USDT"]["total"] == 10000.0
    
    def test_parse_order_status(self, exchange):
        """测试订单状态解析"""
        assert exchange.parse_order_status("live") == "open"
        assert exchange.parse_order_status("filled") == "filled"
        assert exchange.parse_order_status("canceled") == "cancelled"
    
    def test_get_order_params(self, exchange):
        """测试订单参数构建"""
        params = exchange.get_order_params(
            symbol="BTC-USDT",
            side="buy",
            order_type="limit",
            amount=0.1,
            price=50000.0
        )
        
        assert params["instId"] == "BTC-USDT"
        assert params["side"] == "buy"
        assert params["ordType"] == "limit"
        assert params["sz"] == "0.1"
        assert params["px"] == "50000.0"
    
    def test_is_valid_symbol(self, exchange):
        """测试交易对验证"""
        assert exchange.is_valid_symbol("BTC-USDT") == True
        assert exchange.is_valid_symbol("ETH-USDT") == True
        assert exchange.is_valid_symbol("INVALID") == False
    
    def test_get_min_order_size(self, exchange):
        """测试最小订单量"""
        min_size = exchange.get_min_order_size("BTC-USDT")
        assert min_size > 0


class TestExchangeFactory:
    """测试交易所工厂"""
    
    def test_create_binance(self):
        """测试创建 Binance 交易所"""
        from src.exchange.factory import ExchangeFactory
        
        exchange = ExchangeFactory.create("binance", api_key="key", api_secret="secret")
        assert exchange.get_name() == "binance"
    
    def test_create_okx(self):
        """测试创建 OKX 交易所"""
        from src.exchange.factory import ExchangeFactory
        
        exchange = ExchangeFactory.create(
            "okx",
            api_key="key",
            api_secret="secret",
            passphrase="pass"
        )
        assert exchange.get_name() == "okx"
    
    def test_create_unsupported(self):
        """测试创建不支持的交易所"""
        from src.exchange.factory import ExchangeFactory
        
        with pytest.raises(ValueError, match="Unsupported exchange"):
            ExchangeFactory.create("unsupported", api_key="key", api_secret="secret")
    
    def test_list_supported(self):
        """测试列出支持的交易所"""
        from src.exchange.factory import ExchangeFactory
        
        supported = ExchangeFactory.list_supported()
        assert "binance" in supported
        assert "okx" in supported
