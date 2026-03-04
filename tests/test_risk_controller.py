import pytest
from src.risk.controller import RiskController
from src.config import RiskControlConfig

@pytest.fixture
def controller():
    config = RiskControlConfig(
        auto_execute_limit=200,
        confirmation_limit=1000,
        daily_limit=5000,
        timeout_seconds=60
    )
    return RiskController(config)

def test_check_auto_execute(controller):
    """Test auto-execute check for small amounts."""
    result = controller.check_trade(150.0)
    assert result["allowed"] is True
    assert result["requires_confirmation"] is False

def test_check_requires_confirmation(controller):
    """Test confirmation requirement for large amounts."""
    result = controller.check_trade(500.0)
    assert result["allowed"] is True
    assert result["requires_confirmation"] is True

def test_check_exceeds_daily_limit(controller):
    """Test trade exceeding daily limit."""
    # Simulate daily total
    controller.update_daily_total(4900.0)
    
    result = controller.check_trade(200.0)
    assert result["allowed"] is False
    assert "exceeds daily limit" in result["reason"]

def test_get_daily_status(controller):
    """Test getting daily status."""
    controller.update_daily_total(1000.0)
    
    status = controller.get_daily_status()
    assert status["total_amount"] == 1000.0
    assert status["remaining"] == 4000.0
    assert status["limit"] == 5000.0

def test_daily_reset(controller):
    """Test daily reset."""
    controller.update_daily_total(1000.0)
    controller.reset_daily()
    
    status = controller.get_daily_status()
    assert status["total_amount"] == 0.0
