import pytest
from src.monitor.metrics import MetricsCollector

class TestMetrics:
    """测试性能指标收集"""
    
    @pytest.fixture
    def metrics(self):
        return MetricsCollector()
    
    def test_metrics_initialization(self, metrics):
        """测试指标初始化"""
        assert metrics.trade_count == 0
        assert metrics.total_profit == 0.0
        assert metrics.total_loss == 0.0
    
    def test_record_trade(self, metrics):
        """测试记录交易"""
        metrics.record_trade("BTCUSDT", "buy", 100.0, 50000.0)
        
        assert metrics.trade_count == 1
        assert metrics.trades_by_symbol["BTCUSDT"] == 1
    
    def test_record_profit(self, metrics):
        """测试记录盈亏"""
        metrics.record_profit(100.0)
        assert metrics.total_profit == 100.0
        
        metrics.record_loss(50.0)
        assert metrics.total_loss == 50.0
    
    def test_win_rate(self, metrics):
        """测试胜率计算"""
        metrics.record_profit(100.0)
        metrics.record_profit(100.0)
        metrics.record_loss(50.0)
        
        assert metrics.win_rate == 2/3
    
    def test_total_pnl(self, metrics):
        """测试总盈亏"""
        metrics.record_profit(200.0)
        metrics.record_loss(50.0)
        
        assert metrics.total_pnl == 150.0
    
    def test_record_signal(self, metrics):
        """测试记录信号"""
        metrics.record_signal("buy")
        metrics.record_signal("buy")
        metrics.record_signal("sell")
        
        assert metrics.signals_by_type["buy"] == 2
        assert metrics.signals_by_type["sell"] == 1
    
    def test_record_latency(self, metrics):
        """测试记录延迟"""
        metrics.record_latency("api_call", 0.1)
        metrics.record_latency("api_call", 0.2)
        
        assert "api_call" in metrics.latencies
        assert len(metrics.latencies["api_call"]) == 2
    
    def test_average_latency(self, metrics):
        """测试平均延迟"""
        metrics.record_latency("api_call", 0.1)
        metrics.record_latency("api_call", 0.2)
        metrics.record_latency("api_call", 0.3)
        
        avg = metrics.get_average_latency("api_call")
        assert avg == pytest.approx(0.2, rel=0.01)
    
    def test_get_summary(self, metrics):
        """测试获取摘要"""
        metrics.record_trade("BTCUSDT", "buy", 100.0, 50000.0)
        metrics.record_profit(100.0)
        metrics.record_signal("buy")
        
        summary = metrics.get_summary()
        
        assert "trade_count" in summary
        assert "total_pnl" in summary
        assert "win_rate" in summary
        assert "signals" in summary
    
    def test_reset(self, metrics):
        """测试重置"""
        metrics.record_trade("BTCUSDT", "buy", 100.0, 50000.0)
        metrics.record_profit(100.0)
        
        metrics.reset()
        
        assert metrics.trade_count == 0
        assert metrics.total_profit == 0.0
    
    def test_prometheus_format(self, metrics):
        """测试 Prometheus 格式输出"""
        metrics.record_trade("BTCUSDT", "buy", 100.0, 50000.0)
        metrics.record_profit(100.0)
        
        output = metrics.to_prometheus()
        
        assert "crypto_trading_trade_count" in output
        assert "crypto_trading_total_pnl" in output
        assert "crypto_trading_win_rate" in output
