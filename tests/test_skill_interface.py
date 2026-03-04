import pytest
from src.skill.interface import CryptoTradingSkill

@pytest.fixture
def skill():
    return CryptoTradingSkill()

def test_skill_initialization(skill):
    """Test skill initializes correctly."""
    assert skill.name == "crypto-trading"
    assert skill.bot is not None

def test_handle_price_query(skill):
    """Test handling price query."""
    result = skill.handle_command("price BTCUSDT")
    
    assert result is not None
    assert "symbol" in result
    assert "price" in result

def test_handle_status_query(skill):
    """Test handling status query."""
    result = skill.handle_command("status")
    
    assert result is not None
    assert "is_running" in result

def test_handle_backtest_command(skill):
    """Test handling backtest command."""
    result = skill.handle_command("backtest BTCUSDT 30d")
    
    assert result is not None
    assert "metrics" in result or "error" in result

def test_handle_trade_command(skill):
    """Test handling trade command."""
    skill.bot.start()  # Bot must be running
    
    result = skill.handle_command("buy BTCUSDT 100")
    
    assert result is not None
    assert "status" in result

def test_unknown_command(skill):
    """Test handling unknown command."""
    result = skill.handle_command("xyz unknown")
    
    assert "error" in result or "help" in result
