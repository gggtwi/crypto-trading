"""
Trading Logger - 结构化日志系统

支持:
- JSON 结构化输出
- 日志级别控制
- 文件处理器 (支持轮转)
- 专用交易/信号/错误日志方法
"""

import json
import logging
import logging.handlers
from datetime import datetime
from typing import Any, Dict, Optional
from pathlib import Path


class StructuredFormatter(logging.Formatter):
    """结构化日志格式化器"""
    
    def format(self, record: logging.LogRecord) -> str:
        """格式化日志记录为 JSON"""
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        
        # 添加额外字段
        for key, value in record.__dict__.items():
            if key not in [
                'name', 'msg', 'args', 'created', 'filename', 'funcName',
                'levelname', 'levelno', 'lineno', 'module', 'msecs',
                'pathname', 'process', 'processName', 'relativeCreated',
                'stack_info', 'exc_info', 'exc_text', 'thread', 'threadName',
                'message', 'asctime'
            ]:
                log_data[key] = value
        
        return json.dumps(log_data)


class TradingLogger:
    """交易日志器"""
    
    def __init__(self, name: str = "crypto_trading"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        
        # 默认控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(StructuredFormatter())
        self.logger.addHandler(console_handler)
    
    def set_level(self, level: str):
        """设置日志级别"""
        level_map = {
            "DEBUG": logging.DEBUG,
            "INFO": logging.INFO,
            "WARNING": logging.WARNING,
            "ERROR": logging.ERROR,
            "CRITICAL": logging.CRITICAL
        }
        self.logger.setLevel(level_map.get(level.upper(), logging.INFO))
    
    def add_file_handler(
        self,
        file_path: str,
        max_bytes: int = 10 * 1024 * 1024,  # 10MB
        backup_count: int = 5
    ):
        """添加文件处理器 (支持轮转)"""
        Path(file_path).parent.mkdir(parents=True, exist_ok=True)
        
        handler = logging.handlers.RotatingFileHandler(
            file_path,
            maxBytes=max_bytes,
            backupCount=backup_count
        )
        handler.setFormatter(StructuredFormatter())
        self.logger.addHandler(handler)
    
    def debug(self, message: str, **kwargs):
        """调试日志"""
        self.logger.debug(message, extra=kwargs)
    
    def info(self, message: str, **kwargs):
        """信息日志"""
        self.logger.info(message, extra=kwargs)
    
    def warning(self, message: str, **kwargs):
        """警告日志"""
        self.logger.warning(message, extra=kwargs)
    
    def error(self, message: str, **kwargs):
        """错误日志"""
        self.logger.error(message, extra=kwargs)
    
    def critical(self, message: str, **kwargs):
        """严重错误日志"""
        self.logger.critical(message, extra=kwargs)
    
    def log_trade(
        self,
        symbol: str,
        side: str,
        amount: float,
        price: float,
        status: str,
        **kwargs
    ):
        """记录交易"""
        self.info(
            f"Trade: {side} {amount} {symbol} @ {price}",
            event="trade",
            symbol=symbol,
            side=side,
            amount=amount,
            price=price,
            status=status,
            **kwargs
        )
    
    def log_signal(
        self,
        symbol: str,
        signal: str,
        strategy: str,
        indicators: Optional[Dict] = None,
        **kwargs
    ):
        """记录信号"""
        self.info(
            f"Signal: {signal} {symbol} ({strategy})",
            event="signal",
            symbol=symbol,
            signal=signal,
            strategy=strategy,
            indicators=indicators or {},
            **kwargs
        )
    
    def log_error(
        self,
        error_type: str,
        error_message: str,
        context: Optional[Dict] = None,
        **kwargs
    ):
        """记录错误"""
        self.error(
            f"Error ({error_type}): {error_message}",
            event="error",
            error_type=error_type,
            error_message=error_message,
            context=context or {},
            **kwargs
        )
    
    def log_api_call(
        self,
        endpoint: str,
        method: str,
        latency_ms: float,
        status: str,
        **kwargs
    ):
        """记录 API 调用"""
        self.debug(
            f"API: {method} {endpoint} ({latency_ms:.2f}ms)",
            event="api_call",
            endpoint=endpoint,
            method=method,
            latency_ms=latency_ms,
            status=status,
            **kwargs
        )
