import pytest
import logging
import json
from io import StringIO
from src.monitor.logger import TradingLogger, StructuredFormatter

class TestLogger:
    """测试日志系统"""
    
    @pytest.fixture
    def logger(self):
        return TradingLogger("test")
    
    def test_logger_initialization(self, logger):
        """测试日志器初始化"""
        assert logger.logger.name == "test"
    
    def test_log_levels(self, logger, caplog):
        """测试日志级别"""
        # Set logger level to DEBUG to capture all messages
        logger.set_level("DEBUG")
        with caplog.at_level(logging.DEBUG):
            logger.debug("debug message")
            logger.info("info message")
            logger.warning("warning message")
            logger.error("error message")
        
        assert len(caplog.records) == 4
    
    def test_structured_log(self, logger):
        """测试结构化日志"""
        # 创建字符串流捕获输出
        stream = StringIO()
        handler = logging.StreamHandler(stream)
        handler.setFormatter(StructuredFormatter())
        logger.logger.handlers = [handler]
        
        logger.info("trade executed", symbol="BTCUSDT", side="buy", amount=100.0)
        
        output = stream.getvalue()
        log_data = json.loads(output.strip())
        
        assert log_data["message"] == "trade executed"
        assert log_data["symbol"] == "BTCUSDT"
        assert log_data["side"] == "buy"
        assert log_data["amount"] == 100.0
    
    def test_trade_log(self, logger):
        """测试交易日志"""
        stream = StringIO()
        handler = logging.StreamHandler(stream)
        handler.setFormatter(StructuredFormatter())
        logger.logger.handlers = [handler]
        
        logger.log_trade("BTCUSDT", "buy", 100.0, 50000.0, "completed")
        
        output = stream.getvalue()
        log_data = json.loads(output.strip())
        
        assert log_data["event"] == "trade"
        assert log_data["symbol"] == "BTCUSDT"
        assert log_data["status"] == "completed"
    
    def test_signal_log(self, logger):
        """测试信号日志"""
        stream = StringIO()
        handler = logging.StreamHandler(stream)
        handler.setFormatter(StructuredFormatter())
        logger.logger.handlers = [handler]
        
        logger.log_signal("BTCUSDT", "buy", "sma_cross", {"sma_20": 50000})
        
        output = stream.getvalue()
        log_data = json.loads(output.strip())
        
        assert log_data["event"] == "signal"
        assert log_data["signal"] == "buy"
        assert log_data["strategy"] == "sma_cross"
    
    def test_error_log(self, logger):
        """测试错误日志"""
        stream = StringIO()
        handler = logging.StreamHandler(stream)
        handler.setFormatter(StructuredFormatter())
        logger.logger.handlers = [handler]
        
        try:
            raise ValueError("test error")
        except Exception as e:
            logger.log_error("api_call", str(e), {"symbol": "BTCUSDT"})
        
        output = stream.getvalue()
        log_data = json.loads(output.strip())
        
        assert log_data["event"] == "error"
        assert log_data["error_type"] == "api_call"
    
    def test_set_level(self, logger):
        """测试设置日志级别"""
        logger.set_level("DEBUG")
        assert logger.logger.level == logging.DEBUG
        
        logger.set_level("WARNING")
        assert logger.logger.level == logging.WARNING
    
    def test_add_file_handler(self, logger, tmp_path):
        """测试添加文件处理器"""
        log_file = tmp_path / "test.log"
        logger.add_file_handler(str(log_file))
        
        logger.info("test message")
        
        assert log_file.exists()
        content = log_file.read_text()
        assert "test message" in content
    
    def test_extra_fields(self, logger):
        """测试额外字段"""
        stream = StringIO()
        handler = logging.StreamHandler(stream)
        handler.setFormatter(StructuredFormatter())
        logger.logger.handlers = [handler]
        
        logger.info("message", custom_field="value", number=42)
        
        output = stream.getvalue()
        log_data = json.loads(output.strip())
        
        assert log_data["custom_field"] == "value"
        assert log_data["number"] == 42


class TestStructuredFormatter:
    """测试结构化格式化器"""
    
    def test_format(self):
        """测试格式化"""
        formatter = StructuredFormatter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg="test message",
            args=(),
            exc_info=None
        )
        record.symbol = "BTCUSDT"
        
        output = formatter.format(record)
        log_data = json.loads(output)
        
        assert log_data["message"] == "test message"
        assert log_data["level"] == "INFO"
        assert log_data["symbol"] == "BTCUSDT"
