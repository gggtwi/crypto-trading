# tests/test_config.py
import pytest
from src.config import Config, load_config

def test_load_default_config():
    """Test loading default configuration."""
    config = load_config("config.yaml")
    assert config.exchange.name == "binance"
    assert config.risk_control.auto_execute_limit == 200

def test_config_validation():
    """Test config validation with invalid values."""
    with pytest.raises(ValueError):
        from src.config import RiskControlConfig
        RiskControlConfig(auto_execute_limit=-1)
