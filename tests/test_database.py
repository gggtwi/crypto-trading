import pytest
from src.data.database import Database

@pytest.fixture
def db(tmp_path):
    db_path = tmp_path / "test.db"
    return Database(str(db_path))

def test_database_init(db):
    """Test database initialization."""
    assert db.conn is not None

def test_save_and_get_trade(db):
    """Test saving and retrieving trades."""
    trade = {
        "symbol": "BTCUSDT",
        "side": "BUY",
        "amount": 100.0,
        "price": 50000.0,
        "status": "completed"
    }
    trade_id = db.save_trade(trade)
    assert trade_id is not None
    
    trades = db.get_trades(symbol="BTCUSDT")
    assert len(trades) == 1
    assert trades[0]["symbol"] == "BTCUSDT"

def test_save_and_get_strategy(db):
    """Test saving and retrieving strategies."""
    strategy = {
        "name": "ma_cross",
        "config": {"ema_fast": 12, "ema_slow": 26}
    }
    strategy_id = db.save_strategy(strategy)
    assert strategy_id is not None
    
    strategies = db.get_strategies()
    assert len(strategies) == 1

def test_daily_limit(db):
    """Test daily limit tracking."""
    from datetime import date
    today = date.today().isoformat()
    
    limit = db.get_or_create_daily_limit(today)
    assert limit["total_amount"] == 0
    
    db.update_daily_limit(today, 100.0)
    limit = db.get_or_create_daily_limit(today)
    assert limit["total_amount"] == 100.0
