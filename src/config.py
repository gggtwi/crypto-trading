import os
from pathlib import Path
from typing import Optional
import yaml
from pydantic import BaseModel, Field


class ExchangeConfig(BaseModel):
    name: str = "binance"
    testnet: bool = True
    api_key: Optional[str] = None
    api_secret: Optional[str] = None


class RiskControlConfig(BaseModel):
    auto_execute_limit: float = Field(200, gt=0)
    confirmation_limit: float = Field(1000, gt=0)
    daily_limit: float = Field(5000, gt=0)
    timeout_seconds: int = Field(60, gt=0)


class FeishuConfig(BaseModel):
    webhook_url: str = ""
    enabled: bool = False


class NotificationConfig(BaseModel):
    feishu: FeishuConfig = FeishuConfig()


class EncryptionConfig(BaseModel):
    enabled: bool = True
    key_file: str = "data/.key"


class StorageConfig(BaseModel):
    db_path: str = "data/crypto.db"
    klines_path: str = "data/klines"
    encryption: EncryptionConfig = EncryptionConfig()


class Config(BaseModel):
    exchange: ExchangeConfig = ExchangeConfig()
    risk_control: RiskControlConfig = RiskControlConfig()
    notification: NotificationConfig = NotificationConfig()
    storage: StorageConfig = StorageConfig()
    initial_balance: float = Field(10000, gt=0)


# Alias for backwards compatibility
CryptoTradingConfig = Config


def load_config(path: str = "config.yaml") -> Config:
    """Load configuration from YAML file with environment variable support."""
    config_path = Path(path)
    if config_path.exists():
        with open(config_path) as f:
            data = yaml.safe_load(f) or {}
        config = Config(**data)
    else:
        config = Config()
    
    # Override with environment variables if set
    env_api_key = os.environ.get("BINANCE_API_KEY")
    env_api_secret = os.environ.get("BINANCE_API_SECRET")
    
    if env_api_key:
        config.exchange.api_key = env_api_key
    if env_api_secret:
        config.exchange.api_secret = env_api_secret
    
    return config
