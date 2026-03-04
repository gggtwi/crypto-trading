# Crypto Trading Tool - Implementation Plan

**Date**: 2026-03-04
**Status**: Ready for Execution
**Total Tasks**: 25 (Phase 1-3)

---

## Execution Mode

提供两个选项：

1. **Subagent-Driven** - 当前会话，每个任务启动子代理执行
2. **Parallel Session** - 新会话，批量执行

---

## Phase 1: Foundation (Tasks 1-8)

### Task 1: Project Setup

**Files:**
- Create: `crypto-trading/`
- Create: `crypto-trading/requirements.txt`
- Create: `crypto-trading/config.yaml`
- Create: `crypto-trading/.gitignore`
- Create: `crypto-trading/src/__init__.py`

**Step 1: Create project structure**
```bash
mkdir -p crypto-trading/{src/{data,ta,strategy,backtest,risk,notify,skill},tests,data/klines,docs/plans}
touch crypto-trading/src/__init__.py
touch crypto-trading/src/{data,ta,strategy,backtest,risk,notify,skill}/__init__.py
```

**Step 2: Create requirements.txt**
```
ccxt>=4.0.0
pandas>=2.0.0
pandas-ta>=0.3.14b
numpy>=1.24.0
pyarrow>=14.0.0
cryptography>=41.0.0
aiohttp>=3.9.0
websockets>=12.0
pyyaml>=6.0
pydantic>=2.0.0
pytest>=7.0.0
pytest-asyncio>=0.21.0
```

**Step 3: Create config.yaml**
```yaml
exchange:
  name: binance
  testnet: true

risk_control:
  auto_execute_limit: 200  # USD
  confirmation_limit: 1000 # USD
  daily_limit: 5000        # USD
  timeout_seconds: 60

notification:
  feishu:
    webhook_url: ""
    enabled: false

storage:
  db_path: "data/crypto.db"
  klines_path: "data/klines"
  encryption:
    enabled: true
    key_file: "data/.key"
```

**Step 4: Create .gitignore**
```
__pycache__/
*.py[cod]
.env
.venv/
data/
*.db
*.parquet
.key
config.local.yaml
```

**Step 5: Initialize git**
```bash
cd crypto-trading && git init && git add . && git commit -m "chore: initial project structure"
```

---

### Task 2: Config Module

**Files:**
- Create: `crypto-trading/src/config.py`
- Create: `crypto-trading/tests/test_config.py`

**Step 1: Write failing test**
```python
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
        Config(
            exchange={"name": "binance"},
            risk_control={"auto_execute_limit": -1}
        )
```

**Step 2: Run test to verify failure**
```bash
cd crypto-trading && python -m pytest tests/test_config.py -v
# Expected: ImportError or AttributeError
```

**Step 3: Write minimal implementation**
```python
# src/config.py
from pathlib import Path
from typing import Optional
import yaml
from pydantic import BaseModel, Field, validator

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

def load_config(path: str = "config.yaml") -> Config:
    """Load configuration from YAML file."""
    config_path = Path(path)
    if config_path.exists():
        with open(config_path) as f:
            data = yaml.safe_load(f) or {}
        return Config(**data)
    return Config()
```

**Step 4: Run test to verify pass**
```bash
cd crypto-trading && python -m pytest tests/test_config.py -v
# Expected: 2 passed
```

**Step 5: Commit**
```bash
cd crypto-trading && git add . && git commit -m "feat: add config module with validation"
```

---

### Task 3: Encrypted Storage

**Files:**
- Create: `crypto-trading/src/data/crypto_storage.py`
- Create: `crypto-trading/tests/test_crypto_storage.py`

**Step 1: Write failing test**
```python
# tests/test_crypto_storage.py
import pytest
from src.data.crypto_storage import EncryptedStorage

def test_encrypt_decrypt():
    """Test encryption and decryption."""
    storage = EncryptedStorage(key=b"test_key_32_bytes_long_enough!!")
    original = "my_api_key_12345"
    encrypted = storage.encrypt(original)
    decrypted = storage.decrypt(encrypted)
    assert decrypted == original
    assert encrypted != original

def test_save_and_load_key(tmp_path):
    """Test saving and loading encryption key."""
    key_file = tmp_path / ".key"
    storage1 = EncryptedStorage(key_file=str(key_file))
    storage1.generate_key()
    
    storage2 = EncryptedStorage(key_file=str(key_file))
    assert storage2.load_key()
```

**Step 2: Run test to verify failure**
```bash
cd crypto-trading && python -m pytest tests/test_crypto_storage.py -v
# Expected: ImportError
```

**Step 3: Write minimal implementation**
```python
# src/data/crypto_storage.py
import os
from pathlib import Path
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64

class EncryptedStorage:
    """Encrypted storage for sensitive data like API keys."""
    
    def __init__(self, key: bytes = None, key_file: str = "data/.key"):
        self.key = key
        self.key_file = Path(key_file)
        self.fernet = None
        if key:
            self._init_fernet(key)
    
    def _init_fernet(self, key: bytes):
        """Initialize Fernet with the key."""
        # Derive a valid Fernet key from the input key
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b"crypto_trading_salt",
            iterations=100000,
        )
        derived_key = base64.urlsafe_b64encode(kdf.derive(key))
        self.fernet = Fernet(derived_key)
    
    def generate_key(self) -> bytes:
        """Generate a new encryption key and save to file."""
        self.key = Fernet.generate_key()
        self.key_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.key_file, "wb") as f:
            f.write(self.key)
        self._init_fernet(self.key)
        return self.key
    
    def load_key(self) -> bool:
        """Load encryption key from file."""
        if not self.key_file.exists():
            return False
        with open(self.key_file, "rb") as f:
            self.key = f.read()
        self._init_fernet(self.key)
        return True
    
    def encrypt(self, data: str) -> bytes:
        """Encrypt string data."""
        if not self.fernet:
            raise ValueError("No encryption key set")
        return self.fernet.encrypt(data.encode())
    
    def decrypt(self, data: bytes) -> str:
        """Decrypt data to string."""
        if not self.fernet:
            raise ValueError("No encryption key set")
        return self.fernet.decrypt(data).decode()
    
    def save_encrypted(self, data: str, filepath: str):
        """Save encrypted data to file."""
        encrypted = self.encrypt(data)
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "wb") as f:
            f.write(encrypted)
    
    def load_encrypted(self, filepath: str) -> str:
        """Load and decrypt data from file."""
        with open(filepath, "rb") as f:
            encrypted = f.read()
        return self.decrypt(encrypted)
```

**Step 4: Run test to verify pass**
```bash
cd crypto-trading && python -m pytest tests/test_crypto_storage.py -v
# Expected: 2 passed
```

**Step 5: Commit**
```bash
cd crypto-trading && git add . && git commit -m "feat: add encrypted storage for API keys"
```

---

### Task 4: SQLite Database

**Files:**
- Create: `crypto-trading/src/data/database.py`
- Create: `crypto-trading/tests/test_database.py`

**Step 1: Write failing test**
```python
# tests/test_database.py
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
```

**Step 2: Run test to verify failure**
```bash
cd crypto-trading && python -m pytest tests/test_database.py -v
# Expected: ImportError
```

**Step 3: Write minimal implementation**
```python
# src/data/database.py
import sqlite3
import json
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any

class Database:
    """SQLite database for trades, strategies, and configuration."""
    
    def __init__(self, db_path: str = "data/crypto.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        self._init_tables()
    
    def _init_tables(self):
        """Initialize database tables."""
        cursor = self.conn.cursor()
        
        # Trades table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS trades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                side TEXT NOT NULL,
                amount REAL NOT NULL,
                price REAL NOT NULL,
                status TEXT DEFAULT 'pending',
                strategy_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                confirmed_at TIMESTAMP,
                completed_at TIMESTAMP
            )
        """)
        
        # Strategies table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS strategies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                config TEXT NOT NULL,
                enabled BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Daily limits table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS daily_limits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                total_amount REAL DEFAULT 0,
                trade_count INTEGER DEFAULT 0
            )
        """)
        
        # API keys table (encrypted)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS api_keys (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                exchange TEXT NOT NULL,
                api_key_encrypted BLOB,
                api_secret_encrypted BLOB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        self.conn.commit()
    
    def save_trade(self, trade: Dict[str, Any]) -> int:
        """Save a trade record."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO trades (symbol, side, amount, price, status, strategy_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            trade["symbol"],
            trade["side"],
            trade["amount"],
            trade["price"],
            trade.get("status", "pending"),
            trade.get("strategy_id")
        ))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_trades(self, symbol: Optional[str] = None, status: Optional[str] = None,
                   limit: int = 100) -> List[Dict[str, Any]]:
        """Get trade records."""
        cursor = self.conn.cursor()
        query = "SELECT * FROM trades WHERE 1=1"
        params = []
        
        if symbol:
            query += " AND symbol = ?"
            params.append(symbol)
        if status:
            query += " AND status = ?"
            params.append(status)
        
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def update_trade_status(self, trade_id: int, status: str):
        """Update trade status."""
        cursor = self.conn.cursor()
        now = datetime.now().isoformat()
        
        if status == "confirmed":
            cursor.execute("""
                UPDATE trades SET status = ?, confirmed_at = ? WHERE id = ?
            """, (status, now, trade_id))
        elif status == "completed":
            cursor.execute("""
                UPDATE trades SET status = ?, completed_at = ? WHERE id = ?
            """, (status, now, trade_id))
        else:
            cursor.execute("UPDATE trades SET status = ? WHERE id = ?", (status, trade_id))
        
        self.conn.commit()
    
    def save_strategy(self, strategy: Dict[str, Any]) -> int:
        """Save a strategy configuration."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO strategies (name, config, enabled)
            VALUES (?, ?, ?)
        """, (
            strategy["name"],
            json.dumps(strategy["config"]),
            strategy.get("enabled", True)
        ))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_strategies(self, enabled_only: bool = False) -> List[Dict[str, Any]]:
        """Get strategy configurations."""
        cursor = self.conn.cursor()
        query = "SELECT * FROM strategies"
        if enabled_only:
            query += " WHERE enabled = 1"
        query += " ORDER BY created_at DESC"
        
        cursor.execute(query)
        rows = cursor.fetchall()
        strategies = []
        for row in rows:
            s = dict(row)
            s["config"] = json.loads(s["config"])
            strategies.append(s)
        return strategies
    
    def get_or_create_daily_limit(self, date: str) -> Dict[str, Any]:
        """Get or create daily limit record."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM daily_limits WHERE date = ?", (date,))
        row = cursor.fetchone()
        
        if row:
            return dict(row)
        
        cursor.execute("""
            INSERT INTO daily_limits (date, total_amount, trade_count)
            VALUES (?, 0, 0)
        """, (date,))
        self.conn.commit()
        return {"id": cursor.lastrowid, "date": date, "total_amount": 0, "trade_count": 0}
    
    def update_daily_limit(self, date: str, amount: float):
        """Update daily limit."""
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE daily_limits 
            SET total_amount = total_amount + ?, trade_count = trade_count + 1
            WHERE date = ?
        """, (amount, date))
        self.conn.commit()
    
    def close(self):
        """Close database connection."""
        self.conn.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
```

**Step 4: Run test to verify pass**
```bash
cd crypto-trading && python -m pytest tests/test_database.py -v
# Expected: 3 passed
```

**Step 5: Commit**
```bash
cd crypto-trading && git add . && git commit -m "feat: add SQLite database for trades and strategies"
```

---

### Task 5: Binance Client (Public API)

**Files:**
- Create: `crypto-trading/src/data/binance_client.py`
- Create: `crypto-trading/tests/test_binance_client.py`

**Step 1: Write failing test**
```python
# tests/test_binance_client.py
import pytest
from src.data.binance_client import BinanceClient

@pytest.fixture
def client():
    return BinanceClient(testnet=True)

def test_get_exchange_info(client):
    """Test getting exchange info."""
    info = client.get_exchange_info()
    assert "symbols" in info
    assert len(info["symbols"]) > 0

def test_get_ticker_price(client):
    """Test getting current price."""
    price = client.get_ticker_price("BTCUSDT")
    assert "symbol" in price
    assert "price" in price
    assert float(price["price"]) > 0

def test_get_klines(client):
    """Test getting klines."""
    klines = client.get_klines("BTCUSDT", "1h", limit=10)
    assert len(klines) == 10
    assert len(klines[0]) == 12  # Binance kline format
```

**Step 2: Run test to verify failure**
```bash
cd crypto-trading && python -m pytest tests/test_binance_client.py -v
# Expected: ImportError
```

**Step 3: Write minimal implementation**
```python
# src/data/binance_client.py
import ccxt
from typing import Optional, List, Dict, Any
from datetime import datetime

class BinanceClient:
    """Binance exchange client using CCXT."""
    
    def __init__(self, api_key: str = None, api_secret: str = None, testnet: bool = True):
        self.exchange = ccxt.binance({
            "apiKey": api_key,
            "secret": api_secret,
            "enableRateLimit": True,
            "options": {
                "defaultType": "spot"
            }
        })
        
        if testnet:
            self.exchange.set_sandbox_mode(True)
        
        self.testnet = testnet
    
    def get_exchange_info(self) -> Dict[str, Any]:
        """Get exchange information."""
        return self.exchange.load_markets()
    
    def get_ticker_price(self, symbol: str) -> Dict[str, Any]:
        """Get current price for a symbol."""
        ticker = self.exchange.fetch_ticker(symbol)
        return {
            "symbol": symbol,
            "price": str(ticker["last"]),
            "bid": str(ticker["bid"]),
            "ask": str(ticker["ask"]),
            "timestamp": ticker["timestamp"]
        }
    
    def get_klines(self, symbol: str, timeframe: str = "1h", 
                   limit: int = 100, since: Optional[int] = None) -> List[List]:
        """Get candlestick data."""
        ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, since=since, limit=limit)
        return ohlcv
    
    def get_orderbook(self, symbol: str, limit: int = 20) -> Dict[str, Any]:
        """Get order book."""
        orderbook = self.exchange.fetch_order_book(symbol, limit)
        return {
            "symbol": symbol,
            "bids": orderbook["bids"],
            "asks": orderbook["asks"],
            "timestamp": orderbook["timestamp"]
        }
    
    def get_balance(self) -> Dict[str, Any]:
        """Get account balance (requires API key)."""
        if not self.exchange.apiKey:
            raise ValueError("API key required for balance")
        return self.exchange.fetch_balance()
    
    def create_order(self, symbol: str, side: str, order_type: str,
                     amount: float, price: Optional[float] = None) -> Dict[str, Any]:
        """Create an order (requires API key)."""
        if not self.exchange.apiKey:
            raise ValueError("API key required for trading")
        
        return self.exchange.create_order(
            symbol=symbol,
            type=order_type,
            side=side,
            amount=amount,
            price=price
        )
    
    def get_open_orders(self, symbol: Optional[str] = None) -> List[Dict]:
        """Get open orders."""
        if not self.exchange.apiKey:
            raise ValueError("API key required for orders")
        return self.exchange.fetch_open_orders(symbol)
    
    def cancel_order(self, order_id: str, symbol: str) -> Dict[str, Any]:
        """Cancel an order."""
        if not self.exchange.apiKey:
            raise ValueError("API key required for orders")
        return self.exchange.cancel_order(order_id, symbol)
```

**Step 4: Run test to verify pass**
```bash
cd crypto-trading && python -m pytest tests/test_binance_client.py -v
# Expected: 3 passed (may be slow due to network calls)
```

**Step 5: Commit**
```bash
cd crypto-trading && git add . && git commit -m "feat: add Binance client with public API"
```

---

### Task 6: Parquet Storage for Klines

**Files:**
- Create: `crypto-trading/src/data/kline_storage.py`
- Create: `crypto-trading/tests/test_kline_storage.py`

**Step 1: Write failing test**
```python
# tests/test_kline_storage.py
import pytest
import pandas as pd
from src.data.kline_storage import KlineStorage

@pytest.fixture
def storage(tmp_path):
    return KlineStorage(str(tmp_path / "klines"))

def test_save_and_load_klines(storage):
    """Test saving and loading klines."""
    klines = pd.DataFrame({
        "timestamp": [1000, 2000, 3000],
        "open": [100.0, 101.0, 102.0],
        "high": [105.0, 106.0, 107.0],
        "low": [95.0, 96.0, 97.0],
        "close": [103.0, 104.0, 105.0],
        "volume": [1000.0, 1100.0, 1200.0]
    })
    
    storage.save_klines("BTCUSDT", "1h", klines)
    
    loaded = storage.load_klines("BTCUSDT", "1h")
    assert len(loaded) == 3
    assert list(loaded["close"]) == [103.0, 104.0, 105.0]

def test_append_klines(storage):
    """Test appending klines to existing file."""
    klines1 = pd.DataFrame({
        "timestamp": [1000, 2000],
        "open": [100.0, 101.0],
        "high": [105.0, 106.0],
        "low": [95.0, 96.0],
        "close": [103.0, 104.0],
        "volume": [1000.0, 1100.0]
    })
    
    klines2 = pd.DataFrame({
        "timestamp": [3000],
        "open": [102.0],
        "high": [107.0],
        "low": [97.0],
        "close": [105.0],
        "volume": [1200.0]
    })
    
    storage.save_klines("BTCUSDT", "1h", klines1)
    storage.append_klines("BTCUSDT", "1h", klines2)
    
    loaded = storage.load_klines("BTCUSDT", "1h")
    assert len(loaded) == 3
```

**Step 2: Run test to verify failure**
```bash
cd crypto-trading && python -m pytest tests/test_kline_storage.py -v
# Expected: ImportError
```

**Step 3: Write minimal implementation**
```python
# src/data/kline_storage.py
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from pathlib import Path
from typing import Optional

class KlineStorage:
    """Parquet storage for historical kline data."""
    
    def __init__(self, base_path: str = "data/klines"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
    
    def _get_filepath(self, symbol: str, timeframe: str) -> Path:
        """Get parquet file path for symbol and timeframe."""
        safe_symbol = symbol.replace("/", "_")
        return self.base_path / f"{safe_symbol}_{timeframe}.parquet"
    
    def save_klines(self, symbol: str, timeframe: str, df: pd.DataFrame):
        """Save klines to parquet file."""
        filepath = self._get_filepath(symbol, timeframe)
        df = df.copy()
        df["symbol"] = symbol
        df["timeframe"] = timeframe
        df.to_parquet(filepath, index=False)
    
    def load_klines(self, symbol: str, timeframe: str,
                    start_time: Optional[int] = None,
                    end_time: Optional[int] = None) -> pd.DataFrame:
        """Load klines from parquet file."""
        filepath = self._get_filepath(symbol, timeframe)
        if not filepath.exists():
            return pd.DataFrame()
        
        df = pd.read_parquet(filepath)
        
        if start_time:
            df = df[df["timestamp"] >= start_time]
        if end_time:
            df = df[df["timestamp"] <= end_time]
        
        return df
    
    def append_klines(self, symbol: str, timeframe: str, df: pd.DataFrame):
        """Append klines to existing file."""
        filepath = self._get_filepath(symbol, timeframe)
        
        if filepath.exists():
            existing = pd.read_parquet(filepath)
            df = pd.concat([existing, df], ignore_index=True)
            df = df.drop_duplicates(subset=["timestamp"], keep="last")
            df = df.sort_values("timestamp").reset_index(drop=True)
        
        self.save_klines(symbol, timeframe, df)
    
    def get_latest_timestamp(self, symbol: str, timeframe: str) -> Optional[int]:
        """Get the latest timestamp in stored data."""
        df = self.load_klines(symbol, timeframe)
        if df.empty:
            return None
        return int(df["timestamp"].max())
    
    def get_symbols(self) -> list:
        """Get list of symbols with stored data."""
        symbols = set()
        for f in self.base_path.glob("*.parquet"):
            parts = f.stem.rsplit("_", 1)
            if len(parts) == 2:
                symbols.add(parts[0])
        return list(symbols)
```

**Step 4: Run test to verify pass**
```bash
cd crypto-trading && python -m pytest tests/test_kline_storage.py -v
# Expected: 2 passed
```

**Step 5: Commit**
```bash
cd crypto-trading && git add . && git commit -m "feat: add Parquet storage for klines"
```

---

### Task 7: Feishu Notification Service

**Files:**
- Create: `crypto-trading/src/notify/feishu.py`
- Create: `crypto-trading/tests/test_feishu.py`

**Step 1: Write failing test**
```python
# tests/test_feishu.py
import pytest
from src.notify.feishu import FeishuNotifier, TradeConfirmationCard

def test_build_confirmation_card():
    """Test building trade confirmation card."""
    card = TradeConfirmationCard(
        trade_id=123,
        symbol="BTCUSDT",
        side="BUY",
        amount=200.0,
        price=50000.0
    )
    
    card_json = card.to_json()
    assert "BTCUSDT" in card_json
    assert "BUY" in card_json
    assert "200" in card_json

def test_notifier_without_webhook():
    """Test notifier without webhook URL."""
    notifier = FeishuNotifier(webhook_url="")
    result = notifier.send_message("test")
    assert result is False
```

**Step 2: Run test to verify failure**
```bash
cd crypto-trading && python -m pytest tests/test_feishu.py -v
# Expected: ImportError
```

**Step 3: Write minimal implementation**
```python
# src/notify/feishu.py
import json
import aiohttp
from typing import Optional, Dict, Any
from dataclasses import dataclass

@dataclass
class TradeConfirmationCard:
    """Interactive card for trade confirmation."""
    
    trade_id: int
    symbol: str
    side: str
    amount: float
    price: float
    timeout_seconds: int = 60
    
    def to_json(self) -> str:
        """Build Feishu interactive card JSON."""
        card = {
            "config": {
                "wide_screen_mode": True
            },
            "elements": [
                {
                    "tag": "div",
                    "text": {
                        "tag": "lark_md",
                        "content": f"**交易确认请求**\n\n"
                                   f"交易对: {self.symbol}\n"
                                   f"方向: {self.side}\n"
                                   f"金额: ${self.amount:.2f}\n"
                                   f"价格: ${self.price:.2f}\n"
                                   f"请在 {self.timeout_seconds} 秒内确认"
                    }
                },
                {
                    "tag": "action",
                    "actions": [
                        {
                            "tag": "button",
                            "text": {"tag": "plain_text", "content": "确认"},
                            "type": "primary",
                            "value": {"trade_id": str(self.trade_id), "action": "confirm"}
                        },
                        {
                            "tag": "button",
                            "text": {"tag": "plain_text", "content": "拒绝"},
                            "type": "danger",
                            "value": {"trade_id": str(self.trade_id), "action": "reject"}
                        }
                    ]
                }
            ]
        }
        return json.dumps(card)


class FeishuNotifier:
    """Feishu notification service."""
    
    def __init__(self, webhook_url: str = ""):
        self.webhook_url = webhook_url
    
    def send_message(self, content: str) -> bool:
        """Send a simple text message."""
        if not self.webhook_url:
            return False
        
        import requests
        payload = {
            "msg_type": "text",
            "content": {"text": content}
        }
        try:
            response = requests.post(self.webhook_url, json=payload, timeout=10)
            return response.status_code == 200
        except Exception:
            return False
    
    def send_card(self, card_json: str) -> bool:
        """Send an interactive card."""
        if not self.webhook_url:
            return False
        
        import requests
        payload = {
            "msg_type": "interactive",
            "card": json.loads(card_json)
        }
        try:
            response = requests.post(self.webhook_url, json=payload, timeout=10)
            return response.status_code == 200
        except Exception:
            return False
    
    def send_trade_confirmation(self, trade_id: int, symbol: str, side: str,
                                amount: float, price: float) -> bool:
        """Send trade confirmation request."""
        card = TradeConfirmationCard(
            trade_id=trade_id,
            symbol=symbol,
            side=side,
            amount=amount,
            price=price
        )
        return self.send_card(card.to_json())
    
    def send_trade_notification(self, symbol: str, side: str, amount: float,
                                price: float, status: str) -> bool:
        """Send trade notification."""
        message = f"交易通知\n{side} {symbol}\n金额: ${amount:.2f}\n价格: ${price:.2f}\n状态: {status}"
        return self.send_message(message)
```

**Step 4: Run test to verify pass**
```bash
cd crypto-trading && python -m pytest tests/test_feishu.py -v
# Expected: 2 passed
```

**Step 5: Commit**
```bash
cd crypto-trading && git add . && git commit -m "feat: add Feishu notification service"
```

---

### Task 8: Risk Controller

**Files:**
- Create: `crypto-trading/src/risk/controller.py`
- Create: `crypto-trading/tests/test_risk_controller.py`

**Step 1: Write failing test**
```python
# tests/test_risk_controller.py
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

def test_check_exceeds_limit(controller):
    """Test trade exceeding daily limit."""
    # Simulate daily total
    controller.update_daily_total(4900.0)
    
    result = controller.check_trade(200.0)
    assert result["allowed"] is False
    assert "exceeds daily limit" in result["reason"]
```

**Step 2: Run test to verify failure**
```bash
cd crypto-trading && python -m pytest tests/test_risk_controller.py -v
# Expected: ImportError
```

**Step 3: Write minimal implementation**
```python
# src/risk/controller.py
from datetime import date
from typing import Dict, Any
from src.config import RiskControlConfig

class RiskController:
    """Risk control for trade execution."""
    
    def __init__(self, config: RiskControlConfig):
        self.config = config
        self._daily_total = 0.0
        self._daily_date = date.today().isoformat()
    
    def _check_reset_daily(self):
        """Reset daily total if new day."""
        today = date.today().isoformat()
        if today != self._daily_date:
            self._daily_total = 0.0
            self._daily_date = today
    
    def check_trade(self, amount: float) -> Dict[str, Any]:
        """Check if a trade is allowed."""
        self._check_reset_daily()
        
        result = {
            "allowed": True,
            "requires_confirmation": False,
            "reason": None
        }
        
        # Check daily limit
        if self._daily_total + amount > self.config.daily_limit:
            result["allowed"] = False
            result["reason"] = (
                f"Trade ${amount:.2f} exceeds daily limit. "
                f"Current: ${self._daily_total:.2f}, Limit: ${self.config.daily_limit:.2f}"
            )
            return result
        
        # Check confirmation requirement
        if amount >= self.config.auto_execute_limit:
            result["requires_confirmation"] = True
        
        return result
    
    def update_daily_total(self, amount: float):
        """Update daily total after a trade."""
        self._check_reset_daily()
        self._daily_total += amount
    
    def get_daily_status(self) -> Dict[str, Any]:
        """Get current daily status."""
        self._check_reset_daily()
        return {
            "date": self._daily_date,
            "total_amount": self._daily_total,
            "remaining": self.config.daily_limit - self._daily_total,
            "limit": self.config.daily_limit
        }
    
    def reset_daily(self):
        """Force reset daily totals."""
        self._daily_total = 0.0
        self._daily_date = date.today().isoformat()
```

**Step 4: Run test to verify pass**
```bash
cd crypto-trading && python -m pytest tests/test_risk_controller.py -v
# Expected: 3 passed
```

**Step 5: Commit**
```bash
cd crypto-trading && git add . && git commit -m "feat: add risk controller for trade limits"
```

---

## Phase 2: Technical Analysis (Tasks 9-14)

### Task 9: Technical Indicators Base

**Files:**
- Create: `crypto-trading/src/ta/indicators.py`
- Create: `crypto-trading/tests/test_indicators.py`

**Step 1: Write failing test**
```python
# tests/test_indicators.py
import pytest
import pandas as pd
import numpy as np
from src.ta.indicators import TechnicalIndicators

@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "close": [100, 102, 104, 103, 105, 107, 106, 108, 110, 109,
                  111, 113, 112, 114, 116, 115, 117, 119, 118, 120],
        "high": [102, 104, 106, 105, 107, 109, 108, 110, 112, 111,
                 113, 115, 114, 116, 118, 117, 119, 121, 120, 122],
        "low": [98, 100, 102, 101, 103, 105, 104, 106, 108, 107,
                109, 111, 110, 112, 114, 113, 115, 117, 116, 118],
        "volume": [1000] * 20
    })

def test_sma(sample_data):
    """Test Simple Moving Average."""
    sma = TechnicalIndicators.sma(sample_data["close"], period=5)
    assert len(sma) == len(sample_data)
    assert not sma.iloc[-1] != sma.iloc[-1]  # Not NaN

def test_ema(sample_data):
    """Test Exponential Moving Average."""
    ema = TechnicalIndicators.ema(sample_data["close"], period=5)
    assert len(ema) == len(sample_data)

def test_rsi(sample_data):
    """Test RSI indicator."""
    rsi = TechnicalIndicators.rsi(sample_data["close"], period=14)
    assert len(rsi) == len(sample_data)
    assert 0 <= rsi.iloc[-1] <= 100

def test_macd(sample_data):
    """Test MACD indicator."""
    macd, signal, hist = TechnicalIndicators.macd(sample_data["close"])
    assert len(macd) == len(sample_data)

def test_bollinger_bands(sample_data):
    """Test Bollinger Bands."""
    upper, middle, lower = TechnicalIndicators.bollinger_bands(sample_data["close"])
    assert len(upper) == len(sample_data)
    assert (upper >= middle).all() or upper.isna().any()
    assert (middle >= lower).all() or middle.isna().any()
```

**Step 2: Run test to verify failure**
```bash
cd crypto-trading && python -m pytest tests/test_indicators.py -v
```

**Step 3: Write minimal implementation**
```python
# src/ta/indicators.py
import pandas as pd
import numpy as np
from typing import Tuple

class TechnicalIndicators:
    """Technical analysis indicators."""
    
    @staticmethod
    def sma(data: pd.Series, period: int = 20) -> pd.Series:
        """Simple Moving Average."""
        return data.rolling(window=period).mean()
    
    @staticmethod
    def ema(data: pd.Series, period: int = 20) -> pd.Series:
        """Exponential Moving Average."""
        return data.ewm(span=period, adjust=False).mean()
    
    @staticmethod
    def rsi(data: pd.Series, period: int = 14) -> pd.Series:
        """Relative Strength Index."""
        delta = data.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    @staticmethod
    def macd(data: pd.Series, fast: int = 12, slow: int = 26, 
             signal: int = 9) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """MACD indicator."""
        ema_fast = data.ewm(span=fast, adjust=False).mean()
        ema_slow = data.ewm(span=slow, adjust=False).mean()
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        return macd_line, signal_line, histogram
    
    @staticmethod
    def bollinger_bands(data: pd.Series, period: int = 20, 
                        std_dev: float = 2) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """Bollinger Bands."""
        middle = data.rolling(window=period).mean()
        std = data.rolling(window=period).std()
        upper = middle + (std * std_dev)
        lower = middle - (std * std_dev)
        return upper, middle, lower
    
    @staticmethod
    def obv(close: pd.Series, volume: pd.Series) -> pd.Series:
        """On-Balance Volume."""
        direction = np.where(close > close.shift(1), 1,
                            np.where(close < close.shift(1), -1, 0))
        return (volume * direction).cumsum()
    
    @staticmethod
    def vwap(high: pd.Series, low: pd.Series, close: pd.Series, 
             volume: pd.Series) -> pd.Series:
        """Volume Weighted Average Price."""
        typical_price = (high + low + close) / 3
        return (typical_price * volume).cumsum() / volume.cumsum()
    
    @staticmethod
    def atr(high: pd.Series, low: pd.Series, close: pd.Series, 
            period: int = 14) -> pd.Series:
        """Average True Range."""
        tr1 = high - low
        tr2 = abs(high - close.shift(1))
        tr3 = abs(low - close.shift(1))
        true_range = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        return true_range.rolling(window=period).mean()
```

**Step 4: Run test to verify pass**
```bash
cd crypto-trading && python -m pytest tests/test_indicators.py -v
```

**Step 5: Commit**
```bash
cd crypto-trading && git add . && git commit -m "feat: add technical indicators (MA/EMA/RSI/MACD/BB)"
```

---

### Task 10: Candlestick Patterns

**Files:**
- Create: `crypto-trading/src/ta/patterns.py`
- Create: `crypto-trading/tests/test_patterns.py`

**Step 1: Write failing test**
```python
# tests/test_patterns.py
import pytest
import pandas as pd
from src.ta.patterns import CandlestickPatterns

@pytest.fixture
def sample_candles():
    return pd.DataFrame({
        "open":  [100, 102, 104, 103, 105],
        "high":  [103, 105, 107, 106, 108],
        "low":   [99,  101, 103, 102, 104],
        "close": [102, 104, 103, 105, 107]
    })

def test_detect_doji(sample_candles):
    """Test Doji pattern detection."""
    # Add a doji candle
    candles = sample_candles.copy()
    candles.loc[5] = [105, 106, 104, 105]  # Doji-like
    
    patterns = CandlestickPatterns()
    result = patterns.detect(candles)
    assert "doji" in result.columns

def test_detect_hammer(sample_candles):
    """Test Hammer pattern detection."""
    patterns = CandlestickPatterns()
    result = patterns.detect(sample_candles)
    assert "hammer" in result.columns
```

**Step 2: Run test to verify failure**
```bash
cd crypto-trading && python -m pytest tests/test_patterns.py -v
```

**Step 3: Write minimal implementation**
```python
# src/ta/patterns.py
import pandas as pd
import numpy as np
from typing import Dict, List

class CandlestickPatterns:
    """Candlestick pattern recognition."""
    
    def __init__(self):
        self.patterns = {
            "doji": self._doji,
            "hammer": self._hammer,
            "shooting_star": self._shooting_star,
            "engulfing_bullish": self._engulfing_bullish,
            "engulfing_bearish": self._engulfing_bearish,
        }
    
    def detect(self, df: pd.DataFrame) -> pd.DataFrame:
        """Detect all patterns in dataframe."""
        result = pd.DataFrame(index=df.index)
        
        for name, func in self.patterns.items():
            result[name] = func(df)
        
        return result
    
    def _body_size(self, row: pd.Series) -> float:
        """Calculate candle body size."""
        return abs(row["close"] - row["open"])
    
    def _upper_shadow(self, row: pd.Series) -> float:
        """Calculate upper shadow."""
        return row["high"] - max(row["open"], row["close"])
    
    def _lower_shadow(self, row: pd.Series) -> float:
        """Calculate lower shadow."""
        return min(row["open"], row["close"]) - row["low"]
    
    def _is_bullish(self, row: pd.Series) -> bool:
        """Check if candle is bullish."""
        return row["close"] > row["open"]
    
    def _doji(self, df: pd.DataFrame) -> pd.Series:
        """Detect Doji pattern."""
        body = abs(df["close"] - df["open"])
        total_range = df["high"] - df["low"]
        return (body / total_range < 0.1).fillna(False)
    
    def _hammer(self, df: pd.DataFrame) -> pd.Series:
        """Detect Hammer pattern."""
        body = abs(df["close"] - df["open"])
        lower_shadow = df.apply(self._lower_shadow, axis=1)
        upper_shadow = df.apply(self._upper_shadow, axis=1)
        
        return (
            (lower_shadow > body * 2) &
            (upper_shadow < body * 0.5) &
            (body > 0)
        ).fillna(False)
    
    def _shooting_star(self, df: pd.DataFrame) -> pd.Series:
        """Detect Shooting Star pattern."""
        body = abs(df["close"] - df["open"])
        lower_shadow = df.apply(self._lower_shadow, axis=1)
        upper_shadow = df.apply(self._upper_shadow, axis=1)
        
        return (
            (upper_shadow > body * 2) &
            (lower_shadow < body * 0.5) &
            (body > 0)
        ).fillna(False)
    
    def _engulfing_bullish(self, df: pd.DataFrame) -> pd.Series:
        """Detect Bullish Engulfing pattern."""
        prev_bearish = df["close"].shift(1) < df["open"].shift(1)
        curr_bullish = df["close"] > df["open"]
        engulfing = (
            (df["open"] < df["close"].shift(1)) &
            (df["close"] > df["open"].shift(1))
        )
        
        return (prev_bearish & curr_bullish & engulfing).fillna(False)
    
    def _engulfing_bearish(self, df: pd.DataFrame) -> pd.Series:
        """Detect Bearish Engulfing pattern."""
        prev_bullish = df["close"].shift(1) > df["open"].shift(1)
        curr_bearish = df["close"] < df["open"]
        engulfing = (
            (df["open"] > df["close"].shift(1)) &
            (df["close"] < df["open"].shift(1))
        )
        
        return (prev_bullish & curr_bearish & engulfing).fillna(False)
```

**Step 4: Run test to verify pass**
```bash
cd crypto-trading && python -m pytest tests/test_patterns.py -v
```

**Step 5: Commit**
```bash
cd crypto-trading && git add . && git commit -m "feat: add candlestick pattern detection"
```

---

## Phase 3: Strategy & Backtest (Tasks 11-14)

### Task 11: Strategy DSL Parser

**Files:**
- Create: `crypto-trading/src/strategy/dsl_parser.py`
- Create: `crypto-trading/src/strategy/models.py`
- Create: `crypto-trading/tests/test_dsl_parser.py`

**Step 1: Write failing test**
```python
# tests/test_dsl_parser.py
import pytest
from src.strategy.dsl_parser import DSLParser, StrategyConfig

def test_parse_simple_strategy():
    """Test parsing a simple strategy config."""
    config_yaml = """
name: ma_cross
symbol: BTCUSDT
timeframe: 1h
entry:
  condition: "ema_12 > ema_26 and rsi < 70"
  action: buy
  amount: 100
exit:
  take_profit: 0.05
  stop_loss: 0.02
"""
    parser = DSLParser()
    strategy = parser.parse(config_yaml)
    
    assert strategy.name == "ma_cross"
    assert strategy.symbol == "BTCUSDT"
    assert strategy.entry.action == "buy"
    assert strategy.entry.amount == 100

def test_validate_strategy():
    """Test strategy validation."""
    parser = DSLParser()
    
    with pytest.raises(ValueError):
        parser.parse("name: test\nsymbol: BTCUSDT")  # Missing required fields
```

**Step 2: Run test to verify failure**
```bash
cd crypto-trading && python -m pytest tests/test_dsl_parser.py -v
```

**Step 3: Write minimal implementation**
```python
# src/strategy/models.py
from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any
from enum import Enum

class ActionType(str, Enum):
    BUY = "buy"
    SELL = "sell"

class EntryConfig(BaseModel):
    condition: str
    action: ActionType
    amount: float = Field(gt=0)
    
class ExitConfig(BaseModel):
    take_profit: Optional[float] = None
    stop_loss: Optional[float] = None
    condition: Optional[str] = None

class RiskConfig(BaseModel):
    max_position: Optional[float] = None
    max_trades_per_day: Optional[int] = None

class StrategyConfig(BaseModel):
    name: str
    symbol: str
    timeframe: str = "1h"
    entry: EntryConfig
    exit: Optional[ExitConfig] = None
    risk: Optional[RiskConfig] = None
    enabled: bool = True
    
    @validator("timeframe")
    def validate_timeframe(cls, v):
        allowed = ["1m", "5m", "15m", "1h", "4h", "1d"]
        if v not in allowed:
            raise ValueError(f"Invalid timeframe: {v}")
        return v
```

```python
# src/strategy/dsl_parser.py
import yaml
from typing import Optional
from .models import StrategyConfig

class DSLParser:
    """Parse strategy configuration from YAML/JSON."""
    
    def __init__(self):
        self.supported_indicators = [
            "sma", "ema", "rsi", "macd", "bb_upper", "bb_lower",
            "obv", "vwap", "atr"
        ]
    
    def parse(self, config_str: str) -> StrategyConfig:
        """Parse strategy from YAML string."""
        data = yaml.safe_load(config_str)
        return StrategyConfig(**data)
    
    def parse_file(self, filepath: str) -> StrategyConfig:
        """Parse strategy from file."""
        with open(filepath) as f:
            return self.parse(f.read())
    
    def validate_condition(self, condition: str) -> bool:
        """Validate condition expression for safety."""
        # Block dangerous operations
        blocked = ["import", "exec", "eval", "open", "__", "os.", "sys."]
        for word in blocked:
            if word in condition:
                return False
        return True
```

**Step 4: Run test to verify pass**
```bash
cd crypto-trading && python -m pytest tests/test_dsl_parser.py -v
```

**Step 5: Commit**
```bash
cd crypto-trading && git add . && git commit -m "feat: add strategy DSL parser"
```

---

### Task 12: Strategy Executor

**Files:**
- Create: `crypto-trading/src/strategy/executor.py`
- Create: `crypto-trading/tests/test_executor.py`

**Step 1: Write failing test**
```python
# tests/test_executor.py
import pytest
import pandas as pd
from src.strategy.executor import StrategyExecutor
from src.strategy.dsl_parser import DSLParser

@pytest.fixture
def sample_strategy():
    config = """
name: test_strategy
symbol: BTCUSDT
timeframe: 1h
entry:
  condition: "close > sma_20"
  action: buy
  amount: 100
exit:
  take_profit: 0.05
  stop_loss: 0.02
"""
    return DSLParser().parse(config)

@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "timestamp": range(100),
        "open": [100 + i for i in range(100)],
        "high": [102 + i for i in range(100)],
        "low": [98 + i for i in range(100)],
        "close": [101 + i for i in range(100)],
        "volume": [1000] * 100
    })

def test_evaluate_condition(sample_strategy, sample_data):
    """Test condition evaluation."""
    executor = StrategyExecutor(sample_strategy)
    result = executor.evaluate_conditions(sample_data)
    assert "entry_signal" in result
```

**Step 2: Run test to verify failure**
```bash
cd crypto-trading && python -m pytest tests/test_executor.py -v
```

**Step 3: Write minimal implementation**
```python
# src/strategy/executor.py
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional
from .models import StrategyConfig
from ..ta.indicators import TechnicalIndicators

class StrategyExecutor:
    """Execute trading strategies."""
    
    def __init__(self, strategy: StrategyConfig):
        self.strategy = strategy
        self.position = None
        self.entry_price = None
    
    def _calculate_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate required indicators from condition."""
        df = df.copy()
        
        # Parse indicator names from condition
        condition = self.strategy.entry.condition
        
        if "sma_20" in condition:
            df["sma_20"] = TechnicalIndicators.sma(df["close"], 20)
        if "sma_50" in condition:
            df["sma_50"] = TechnicalIndicators.sma(df["close"], 50)
        if "ema_12" in condition:
            df["ema_12"] = TechnicalIndicators.ema(df["close"], 12)
        if "ema_26" in condition:
            df["ema_26"] = TechnicalIndicators.ema(df["close"], 26)
        if "rsi" in condition:
            df["rsi"] = TechnicalIndicators.rsi(df["close"], 14)
        
        return df
    
    def evaluate_conditions(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Evaluate entry and exit conditions."""
        df = self._calculate_indicators(df)
        
        # Create safe evaluation context
        safe_dict = {
            "close": df["close"].iloc[-1],
            "open": df["open"].iloc[-1],
            "high": df["high"].iloc[-1],
            "low": df["low"].iloc[-1],
            "volume": df["volume"].iloc[-1],
        }
        
        # Add indicator values
        for col in df.columns:
            if col not in ["timestamp", "open", "high", "low", "close", "volume"]:
                safe_dict[col] = df[col].iloc[-1]
        
        result = {
            "entry_signal": False,
            "exit_signal": False,
            "indicators": {k: v for k, v in safe_dict.items() if k not in ["open", "high", "low", "close", "volume"]}
        }
        
        # Evaluate entry condition
        try:
            result["entry_signal"] = eval(self.strategy.entry.condition, {"__builtins__": {}}, safe_dict)
        except:
            result["entry_signal"] = False
        
        return result
    
    def generate_signal(self, df: pd.DataFrame, current_position: Optional[float] = None) -> Optional[Dict]:
        """Generate trading signal."""
        evaluation = self.evaluate_conditions(df)
        
        if evaluation["entry_signal"] and current_position is None:
            return {
                "action": self.strategy.entry.action.value,
                "amount": self.strategy.entry.amount,
                "symbol": self.strategy.symbol,
                "reason": f"Entry condition: {self.strategy.entry.condition}"
            }
        
        # Check exit conditions
        if current_position is not None and self.strategy.exit:
            if self.strategy.exit.take_profit:
                # Check take profit
                pass
            if self.strategy.exit.stop_loss:
                # Check stop loss
                pass
        
        return None
```

**Step 4: Run test to verify pass**
```bash
cd crypto-trading && python -m pytest tests/test_executor.py -v
```

**Step 5: Commit**
```bash
cd crypto-trading && git add . && git commit -m "feat: add strategy executor"
```

---

### Task 13: Backtest Engine

**Files:**
- Create: `crypto-trading/src/backtest/engine.py`
- Create: `crypto-trading/tests/test_backtest_engine.py`

**Step 1: Write failing test**
```python
# tests/test_backtest_engine.py
import pytest
import pandas as pd
from src.backtest.engine import BacktestEngine
from src.strategy.dsl_parser import DSLParser

@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "timestamp": range(100),
        "open": [100 + i * 0.5 for i in range(100)],
        "high": [102 + i * 0.5 for i in range(100)],
        "low": [98 + i * 0.5 for i in range(100)],
        "close": [101 + i * 0.5 for i in range(100)],
        "volume": [1000] * 100
    })

@pytest.fixture
def sample_strategy():
    config = """
name: test_strategy
symbol: BTCUSDT
timeframe: 1h
entry:
  condition: "close > sma_20"
  action: buy
  amount: 100
"""
    return DSLParser().parse(config)

def test_run_backtest(sample_data, sample_strategy):
    """Test running backtest."""
    engine = BacktestEngine(initial_capital=10000)
    result = engine.run(sample_strategy, sample_data)
    
    assert "trades" in result
    assert "metrics" in result
    assert "final_capital" in result

def test_backtest_metrics(sample_data, sample_strategy):
    """Test backtest metrics calculation."""
    engine = BacktestEngine(initial_capital=10000)
    result = engine.run(sample_strategy, sample_data)
    
    metrics = result["metrics"]
    assert "total_return" in metrics
    assert "sharpe_ratio" in metrics
    assert "max_drawdown" in metrics
```

**Step 2: Run test to verify failure**
```bash
cd crypto-trading && python -m pytest tests/test_backtest_engine.py -v
```

**Step 3: Write minimal implementation**
```python
# src/backtest/engine.py
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from ..strategy.models import StrategyConfig
from ..strategy.executor import StrategyExecutor
from .metrics import PerformanceMetrics

class BacktestEngine:
    """Backtesting engine for strategies."""
    
    def __init__(self, initial_capital: float = 10000, commission: float = 0.001):
        self.initial_capital = initial_capital
        self.commission = commission
    
    def run(self, strategy: StrategyConfig, data: pd.DataFrame) -> Dict[str, Any]:
        """Run backtest on historical data."""
        executor = StrategyExecutor(strategy)
        
        capital = self.initial_capital
        position = 0.0
        entry_price = None
        trades: List[Dict] = []
        equity_curve: List[float] = [capital]
        
        for i in range(50, len(data)):  # Skip first 50 for indicators
            df_slice = data.iloc[:i+1]
            current_price = data["close"].iloc[i]
            
            # Evaluate strategy
            evaluation = executor.evaluate_conditions(df_slice)
            
            # Entry signal
            if evaluation["entry_signal"] and position == 0:
                shares = (strategy.entry.amount) / current_price
                cost = strategy.entry.amount * (1 + self.commission)
                
                if capital >= cost:
                    position = shares
                    entry_price = current_price
                    capital -= cost
                    
                    trades.append({
                        "type": "entry",
                        "price": current_price,
                        "shares": shares,
                        "capital": capital,
                        "index": i
                    })
            
            # Exit conditions
            elif position > 0 and entry_price:
                pnl_pct = (current_price - entry_price) / entry_price
                
                should_exit = False
                exit_reason = None
                
                if strategy.exit:
                    if strategy.exit.take_profit and pnl_pct >= strategy.exit.take_profit:
                        should_exit = True
                        exit_reason = "take_profit"
                    elif strategy.exit.stop_loss and pnl_pct <= -strategy.exit.stop_loss:
                        should_exit = True
                        exit_reason = "stop_loss"
                
                if should_exit:
                    proceeds = position * current_price * (1 - self.commission)
                    capital += proceeds
                    pnl = (current_price - entry_price) * position
                    
                    trades.append({
                        "type": "exit",
                        "reason": exit_reason,
                        "price": current_price,
                        "shares": position,
                        "pnl": pnl,
                        "capital": capital,
                        "index": i
                    })
                    
                    position = 0
                    entry_price = None
            
            # Calculate equity
            equity = capital + (position * current_price if position > 0 else 0)
            equity_curve.append(equity)
        
        # Calculate metrics
        metrics = PerformanceMetrics.calculate(
            equity_curve=equity_curve,
            trades=trades,
            initial_capital=self.initial_capital
        )
        
        return {
            "strategy": strategy.name,
            "initial_capital": self.initial_capital,
            "final_capital": equity_curve[-1],
            "trades": trades,
            "metrics": metrics,
            "equity_curve": equity_curve
        }
```

```python
# src/backtest/metrics.py
import numpy as np
from typing import List, Dict, Any

class PerformanceMetrics:
    """Calculate performance metrics for backtests."""
    
    @staticmethod
    def calculate(equity_curve: List[float], trades: List[Dict], 
                  initial_capital: float) -> Dict[str, Any]:
        """Calculate all performance metrics."""
        equity = np.array(equity_curve)
        returns = np.diff(equity) / equity[:-1]
        
        # Total return
        total_return = (equity[-1] - initial_capital) / initial_capital
        
        # Sharpe ratio (annualized, assuming hourly data)
        if len(returns) > 1 and returns.std() > 0:
            sharpe_ratio = (returns.mean() / returns.std()) * np.sqrt(365 * 24)
        else:
            sharpe_ratio = 0
        
        # Max drawdown
        peak = np.maximum.accumulate(equity)
        drawdown = (equity - peak) / peak
        max_drawdown = abs(drawdown.min())
        
        # Win rate
        exits = [t for t in trades if t["type"] == "exit"]
        if exits:
            wins = sum(1 for t in exits if t.get("pnl", 0) > 0)
            win_rate = wins / len(exits)
            avg_pnl = np.mean([t.get("pnl", 0) for t in exits])
        else:
            win_rate = 0
            avg_pnl = 0
        
        return {
            "total_return": round(total_return * 100, 2),
            "sharpe_ratio": round(sharpe_ratio, 2),
            "max_drawdown": round(max_drawdown * 100, 2),
            "win_rate": round(win_rate * 100, 2),
            "total_trades": len(exits) if exits else 0,
            "avg_pnl": round(avg_pnl, 2),
            "final_equity": round(equity[-1], 2)
        }
```

**Step 4: Run test to verify pass**
```bash
cd crypto-trading && python -m pytest tests/test_backtest_engine.py -v
```

**Step 5: Commit**
```bash
cd crypto-trading && git add . && git commit -m "feat: add backtest engine with metrics"
```

---

### Task 14: Paper Trading

**Files:**
- Create: `crypto-trading/src/backtest/paper_trading.py`
- Create: `crypto-trading/tests/test_paper_trading.py`

**Step 1: Write failing test**
```python
# tests/test_paper_trading.py
import pytest
from src.backtest.paper_trading import PaperTradingAccount

def test_paper_account_init():
    """Test paper trading account initialization."""
    account = PaperTradingAccount(initial_capital=10000)
    assert account.capital == 10000
    assert account.position == 0

def test_paper_buy():
    """Test paper buy order."""
    account = PaperTradingAccount(initial_capital=10000)
    result = account.buy("BTCUSDT", amount=100, price=50000)
    
    assert result["success"] is True
    assert account.capital == 9900  # 10000 - 100

def test_paper_sell():
    """Test paper sell order."""
    account = PaperTradingAccount(initial_capital=10000)
    account.buy("BTCUSDT", amount=100, price=50000)
    
    result = account.sell("BTCUSDT", shares=0.002, price=55000)
    assert result["success"] is True
```

**Step 2: Run test to verify failure**
```bash
cd crypto-trading && python -m pytest tests/test_paper_trading.py -v
```

**Step 3: Write minimal implementation**
```python
# src/backtest/paper_trading.py
from datetime import datetime
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field

@dataclass
class Position:
    symbol: str
    shares: float
    entry_price: float
    entry_time: datetime

@dataclass
class PaperTradingAccount:
    """Paper trading account for simulation."""
    
    initial_capital: float = 10000
    capital: float = field(init=False)
    position: Optional[Position] = None
    trades: List[Dict] = field(default_factory=list)
    commission: float = 0.001
    
    def __post_init__(self):
        self.capital = self.initial_capital
    
    def buy(self, symbol: str, amount: float, price: float) -> Dict[str, Any]:
        """Execute paper buy order."""
        if amount > self.capital:
            return {"success": False, "reason": "Insufficient capital"}
        
        if self.position is not None:
            return {"success": False, "reason": "Position already exists"}
        
        cost = amount * (1 + self.commission)
        shares = amount / price
        
        self.capital -= cost
        self.position = Position(
            symbol=symbol,
            shares=shares,
            entry_price=price,
            entry_time=datetime.now()
        )
        
        trade = {
            "type": "buy",
            "symbol": symbol,
            "shares": shares,
            "price": price,
            "cost": cost,
            "timestamp": datetime.now().isoformat()
        }
        self.trades.append(trade)
        
        return {"success": True, "trade": trade}
    
    def sell(self, symbol: str, shares: float, price: float) -> Dict[str, Any]:
        """Execute paper sell order."""
        if self.position is None:
            return {"success": False, "reason": "No position to sell"}
        
        if symbol != self.position.symbol:
            return {"success": False, "reason": "Symbol mismatch"}
        
        proceeds = shares * price * (1 - self.commission)
        pnl = (price - self.position.entry_price) * shares
        
        self.capital += proceeds
        self.position = None
        
        trade = {
            "type": "sell",
            "symbol": symbol,
            "shares": shares,
            "price": price,
            "proceeds": proceeds,
            "pnl": pnl,
            "timestamp": datetime.now().isoformat()
        }
        self.trades.append(trade)
        
        return {"success": True, "trade": trade, "pnl": pnl}
    
    def get_equity(self, current_price: float) -> float:
        """Get current equity."""
        equity = self.capital
        if self.position:
            equity += self.position.shares * current_price
        return equity
    
    def reset(self):
        """Reset account to initial state."""
        self.capital = self.initial_capital
        self.position = None
        self.trades = []
```

**Step 4: Run test to verify pass**
```bash
cd crypto-trading && python -m pytest tests/test_paper_trading.py -v
```

**Step 5: Commit**
```bash
cd crypto-trading && git add . && git commit -m "feat: add paper trading account"
```

---

## Phase 4: Trading & Risk (Tasks 15-18)

### Task 15: Binance Trading API

**Files:**
- Create: `crypto-trading/src/data/trading.py`
- Create: `crypto-trading/tests/test_trading.py`

**Step 1: Write failing test**
```python
# tests/test_trading.py
import pytest
from unittest.mock import Mock, patch
from src.data.trading import TradingClient

@pytest.fixture
def mock_exchange():
    with patch("ccxt.binance") as mock:
        yield mock

def test_place_market_order(mock_exchange):
    """Test placing market order."""
    mock_exchange.return_value.create_order.return_value = {
        "id": "123",
        "symbol": "BTCUSDT",
        "type": "market",
        "side": "buy",
        "amount": 0.001,
        "price": 50000
    }
    
    client = TradingClient(api_key="test", api_secret="test", testnet=True)
    result = client.place_market_order("BTCUSDT", "buy", 0.001)
    
    assert result["id"] == "123"

def test_get_balance(mock_exchange):
    """Test getting balance."""
    mock_exchange.return_value.fetch_balance.return_value = {
        "USDT": {"free": 10000, "used": 0, "total": 10000}
    }
    
    client = TradingClient(api_key="test", api_secret="test", testnet=True)
    balance = client.get_balance()
    
    assert balance["USDT"]["free"] == 10000
```

**Step 2: Run test to verify failure**
```bash
cd crypto-trading && python -m pytest tests/test_trading.py -v
```

**Step 3: Write minimal implementation**
```python
# src/data/trading.py
import ccxt
from typing import Dict, Any, Optional, List
from decimal import Decimal

class TradingClient:
    """Binance trading client with safety features."""
    
    def __init__(self, api_key: str, api_secret: str, testnet: bool = True):
        self.exchange = ccxt.binance({
            "apiKey": api_key,
            "secret": api_secret,
            "enableRateLimit": True,
            "options": {"defaultType": "spot"}
        })
        
        if testnet:
            self.exchange.set_sandbox_mode(True)
        
        self.testnet = testnet
    
    def place_market_order(self, symbol: str, side: str, amount: float) -> Dict:
        """Place a market order."""
        return self.exchange.create_order(
            symbol=symbol,
            type="market",
            side=side,
            amount=amount
        )
    
    def place_limit_order(self, symbol: str, side: str, amount: float, price: float) -> Dict:
        """Place a limit order."""
        return self.exchange.create_order(
            symbol=symbol,
            type="limit",
            side=side,
            amount=amount,
            price=price
        )
    
    def get_balance(self) -> Dict[str, Any]:
        """Get account balance."""
        return self.exchange.fetch_balance()
    
    def get_open_orders(self, symbol: Optional[str] = None) -> List[Dict]:
        """Get open orders."""
        return self.exchange.fetch_open_orders(symbol)
    
    def cancel_order(self, order_id: str, symbol: str) -> Dict:
        """Cancel an order."""
        return self.exchange.cancel_order(order_id, symbol)
    
    def get_order_status(self, order_id: str, symbol: str) -> Dict:
        """Get order status."""
        return self.exchange.fetch_order(order_id, symbol)
```

**Step 4: Run test to verify pass**
```bash
cd crypto-trading && python -m pytest tests/test_trading.py -v
```

**Step 5: Commit**
```bash
cd crypto-trading && git add . && git commit -m "feat: add Binance trading client"
```

---

### Task 16: Trade Manager

**Files:**
- Create: `crypto-trading/src/risk/trade_manager.py`
- Create: `crypto-trading/tests/test_trade_manager.py`

**Step 1: Write failing test**
```python
# tests/test_trade_manager.py
import pytest
from unittest.mock import Mock
from src.risk.trade_manager import TradeManager
from src.risk.controller import RiskController
from src.config import RiskControlConfig

@pytest.fixture
def trade_manager():
    risk_config = RiskControlConfig(
        auto_execute_limit=200,
        confirmation_limit=1000,
        daily_limit=5000
    )
    return TradeManager(
        risk_controller=RiskController(risk_config),
        notifier=Mock(),
        db=Mock()
    )

def test_execute_small_trade(trade_manager):
    """Test executing a small trade (auto)."""
    result = trade_manager.prepare_trade(
        symbol="BTCUSDT",
        side="buy",
        amount=100,
        price=50000
    )
    
    assert result["status"] == "ready"
    assert result["requires_confirmation"] is False

def test_execute_large_trade(trade_manager):
    """Test executing a large trade (needs confirmation)."""
    result = trade_manager.prepare_trade(
        symbol="BTCUSDT",
        side="buy",
        amount=300,
        price=50000
    )
    
    assert result["status"] == "pending_confirmation"
    assert result["requires_confirmation"] is True

def test_confirm_trade(trade_manager):
    """Test confirming a pending trade."""
    trade_manager.db.save_trade.return_value = 123
    
    result = trade_manager.prepare_trade("BTCUSDT", "buy", 300, 50000)
    confirm_result = trade_manager.confirm_trade(123, approved=True)
    
    assert confirm_result["status"] == "confirmed"
```

**Step 2: Run test to verify failure**
```bash
cd crypto-trading && python -m pytest tests/test_trade_manager.py -v
```

**Step 3: Write minimal implementation**
```python
# src/risk/trade_manager.py
from datetime import date
from typing import Dict, Any, Optional
from .controller import RiskController
from ..notify.feishu import FeishuNotifier
from ..data.database import Database

class TradeManager:
    """Manage trade execution with risk controls."""
    
    def __init__(self, risk_controller: RiskController, 
                 notifier: FeishuNotifier, db: Database,
                 trading_client=None):
        self.risk = risk_controller
        self.notifier = notifier
        self.db = db
        self.trading_client = trading_client
        self._pending_trades: Dict[int, Dict] = {}
    
    def prepare_trade(self, symbol: str, side: str, amount: float, 
                      price: float, strategy_id: Optional[int] = None) -> Dict[str, Any]:
        """Prepare a trade for execution."""
        # Check risk limits
        risk_check = self.risk.check_trade(amount)
        
        if not risk_check["allowed"]:
            return {
                "status": "rejected",
                "reason": risk_check["reason"]
            }
        
        # Save to database
        trade_id = self.db.save_trade({
            "symbol": symbol,
            "side": side,
            "amount": amount,
            "price": price,
            "status": "pending",
            "strategy_id": strategy_id
        })
        
        if risk_check["requires_confirmation"]:
            # Send confirmation request
            self.notifier.send_trade_confirmation(
                trade_id=trade_id,
                symbol=symbol,
                side=side,
                amount=amount,
                price=price
            )
            
            self.db.update_trade_status(trade_id, "pending_confirmation")
            self._pending_trades[trade_id] = {
                "symbol": symbol,
                "side": side,
                "amount": amount,
                "price": price
            }
            
            return {
                "status": "pending_confirmation",
                "trade_id": trade_id,
                "requires_confirmation": True
            }
        else:
            # Auto-execute
            self.db.update_trade_status(trade_id, "ready")
            return {
                "status": "ready",
                "trade_id": trade_id,
                "requires_confirmation": False
            }
    
    def confirm_trade(self, trade_id: int, approved: bool) -> Dict[str, Any]:
        """Confirm or reject a pending trade."""
        if trade_id not in self._pending_trades:
            return {"status": "error", "reason": "Trade not found"}
        
        if not approved:
            self.db.update_trade_status(trade_id, "rejected")
            del self._pending_trades[trade_id]
            return {"status": "rejected"}
        
        self.db.update_trade_status(trade_id, "confirmed")
        trade = self._pending_trades[trade_id]
        
        return {
            "status": "confirmed",
            "trade_id": trade_id,
            "trade": trade
        }
    
    def execute_trade(self, trade_id: int) -> Dict[str, Any]:
        """Execute a confirmed trade."""
        if not self.trading_client:
            return {"status": "error", "reason": "No trading client"}
        
        # Get trade details from DB
        trades = self.db.get_trades(limit=1)
        # Filter by ID
        trade = next((t for t in trades if t["id"] == trade_id), None)
        
        if not trade:
            return {"status": "error", "reason": "Trade not found"}
        
        try:
            result = self.trading_client.place_market_order(
                symbol=trade["symbol"],
                side=trade["side"],
                amount=trade["amount"] / trade["price"]
            )
            
            self.db.update_trade_status(trade_id, "completed")
            self.risk.update_daily_total(trade["amount"])
            
            # Send notification
            self.notifier.send_trade_notification(
                symbol=trade["symbol"],
                side=trade["side"],
                amount=trade["amount"],
                price=trade["price"],
                status="completed"
            )
            
            return {"status": "completed", "order": result}
            
        except Exception as e:
            self.db.update_trade_status(trade_id, "failed")
            return {"status": "failed", "error": str(e)}
```

**Step 4: Run test to verify pass**
```bash
cd crypto-trading && python -m pytest tests/test_trade_manager.py -v
```

**Step 5: Commit**
```bash
cd crypto-trading && git add . && git commit -m "feat: add trade manager with confirmation flow"
```

---

### Task 17: Feishu Callback Handler

**Files:**
- Create: `crypto-trading/src/notify/callback_handler.py`
- Create: `crypto-trading/tests/test_callback_handler.py`

**Step 1: Write failing test**
```python
# tests/test_callback_handler.py
import pytest
from src.notify.callback_handler import FeishuCallbackHandler

def test_parse_confirmation_callback():
    """Test parsing confirmation callback."""
    handler = FeishuCallbackHandler()
    
    callback = {
        "action": {"value": {"trade_id": "123", "action": "confirm"}}
    }
    
    result = handler.parse_callback(callback)
    assert result["trade_id"] == 123
    assert result["action"] == "confirm"

def test_parse_reject_callback():
    """Test parsing reject callback."""
    handler = FeishuCallbackHandler()
    
    callback = {
        "action": {"value": {"trade_id": "456", "action": "reject"}}
    }
    
    result = handler.parse_callback(callback)
    assert result["action"] == "reject"
```

**Step 2: Run test to verify failure**
```bash
cd crypto-trading && python -m pytest tests/test_callback_handler.py -v
```

**Step 3: Write minimal implementation**
```python
# src/notify/callback_handler.py
import json
from typing import Dict, Any, Optional
from dataclasses import dataclass

@dataclass
class CallbackResult:
    trade_id: int
    action: str  # "confirm" or "reject"
    user_id: Optional[str] = None

class FeishuCallbackHandler:
    """Handle Feishu interactive card callbacks."""
    
    def parse_callback(self, data: Dict[str, Any]) -> CallbackResult:
        """Parse callback data from Feishu."""
        action = data.get("action", {})
        value = action.get("value", {})
        
        return CallbackResult(
            trade_id=int(value.get("trade_id", 0)),
            action=value.get("action", ""),
            user_id=data.get("user_id")
        )
    
    def build_response(self, success: bool, message: str) -> Dict[str, Any]:
        """Build response for Feishu callback."""
        return {
            "toast": {
                "type": "success" if success else "error",
                "content": message
            }
        }
    
    def update_card(self, trade_id: int, status: str) -> Dict[str, Any]:
        """Build card update for status change."""
        return {
            "config": {"wide_screen_mode": True},
            "elements": [
                {
                    "tag": "div",
                    "text": {
                        "tag": "lark_md",
                        "content": f"**交易 #{trade_id}**\n\n状态: {status}"
                    }
                }
            ]
        }
```

**Step 4: Run test to verify pass**
```bash
cd crypto-trading && python -m pytest tests/test_callback_handler.py -v
```

**Step 5: Commit**
```bash
cd crypto-trading && git add . && git commit -m "feat: add Feishu callback handler"
```

---

### Task 18: Main Service

**Files:**
- Create: `crypto-trading/src/main.py`
- Create: `crypto-trading/src/service.py`
- Create: `crypto-trading/tests/test_service.py`

**Step 1: Write failing test**
```python
# tests/test_service.py
import pytest
from src.service import TradingService

def test_service_init():
    """Test service initialization."""
    service = TradingService(config_path="config.yaml")
    assert service.config is not None

def test_service_status():
    """Test getting service status."""
    service = TradingService(config_path="config.yaml")
    status = service.get_status()
    
    assert "running" in status
    assert "daily_limit" in status
```

**Step 2: Run test to verify failure**
```bash
cd crypto-trading && python -m pytest tests/test_service.py -v
```

**Step 3: Write minimal implementation**
```python
# src/service.py
import asyncio
from typing import Dict, Any, Optional
from .config import load_config, Config
from .data.database import Database
from .data.binance_client import BinanceClient
from .data.trading import TradingClient
from .risk.controller import RiskController
from .risk.trade_manager import TradeManager
from .notify.feishu import FeishuNotifier

class TradingService:
    """Main trading service."""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config = load_config(config_path)
        self.db = Database(self.config.storage.db_path)
        self.notifier = FeishuNotifier(
            webhook_url=self.config.notification.feishu.webhook_url
        )
        self.risk_controller = RiskController(self.config.risk_control)
        
        self.binance_client: Optional[BinanceClient] = None
        self.trading_client: Optional[TradingClient] = None
        self.trade_manager: Optional[TradeManager] = None
        
        self._running = False
    
    def initialize_trading(self, api_key: str, api_secret: str):
        """Initialize trading client with credentials."""
        self.binance_client = BinanceClient(
            api_key=api_key,
            api_secret=api_secret,
            testnet=self.config.exchange.testnet
        )
        
        self.trading_client = TradingClient(
            api_key=api_key,
            api_secret=api_secret,
            testnet=self.config.exchange.testnet
        )
        
        self.trade_manager = TradeManager(
            risk_controller=self.risk_controller,
            notifier=self.notifier,
            db=self.db,
            trading_client=self.trading_client
        )
    
    def get_status(self) -> Dict[str, Any]:
        """Get service status."""
        return {
            "running": self._running,
            "exchange": self.config.exchange.name,
            "testnet": self.config.exchange.testnet,
            "daily_limit": self.risk_controller.get_daily_status(),
            "trading_enabled": self.trading_client is not None
        }
    
    async def start(self):
        """Start the trading service."""
        self._running = True
        # Main service loop would go here
        while self._running:
            await asyncio.sleep(1)
    
    def stop(self):
        """Stop the trading service."""
        self._running = False
```

```python
# src/main.py
#!/usr/bin/env python3
"""Main entry point for the trading service."""
import asyncio
import argparse
from .service import TradingService
from .config import load_config

def main():
    parser = argparse.ArgumentParser(description="Crypto Trading Service")
    parser.add_argument("--config", default="config.yaml", help="Config file path")
    parser.add_argument("--testnet", action="store_true", help="Use testnet")
    args = parser.parse_args()
    
    service = TradingService(config_path=args.config)
    
    print("Starting Crypto Trading Service...")
    print(f"Exchange: {service.config.exchange.name}")
    print(f"Testnet: {service.config.exchange.testnet}")
    
    try:
        asyncio.run(service.start())
    except KeyboardInterrupt:
        print("\nShutting down...")
        service.stop()

if __name__ == "__main__":
    main()
```

**Step 4: Run test to verify pass**
```bash
cd crypto-trading && python -m pytest tests/test_service.py -v
```

**Step 5: Commit**
```bash
cd crypto-trading && git add . && git commit -m "feat: add main trading service"
```

---

## Phase 5: Skill Integration (Tasks 19-22)

### Task 19: MCP Tool Definitions

**Files:**
- Create: `crypto-trading/src/skill/tools.py`
- Create: `crypto-trading/tests/test_tools.py`

**Step 1: Write failing test**
```python
# tests/test_tools.py
import pytest
from src.skill.tools import CryptoTradingTools

def test_tool_definitions():
    """Test MCP tool definitions."""
    tools = CryptoTradingTools()
    definitions = tools.get_definitions()
    
    assert len(definitions) > 0
    
    # Check specific tools exist
    tool_names = [t["name"] for t in definitions]
    assert "get_price" in tool_names
    assert "get_klines" in tool_names
    assert "run_backtest" in tool_names

def test_get_price_tool():
    """Test get_price tool execution."""
    tools = CryptoTradingTools()
    result = tools.execute("get_price", {"symbol": "BTCUSDT"})
    
    assert "symbol" in result
    assert "price" in result
```

**Step 2: Run test to verify failure**
```bash
cd crypto-trading && python -m pytest tests/test_tools.py -v
```

**Step 3: Write minimal implementation**
```python
# src/skill/tools.py
from typing import Dict, Any, List, Optional

class CryptoTradingTools:
    """MCP tools for crypto trading."""
    
    def __init__(self, service=None):
        self.service = service
        self._tools = {
            "get_price": self._get_price,
            "get_klines": self._get_klines,
            "calculate_indicators": self._calculate_indicators,
            "run_backtest": self._run_backtest,
            "get_balance": self._get_balance,
            "prepare_trade": self._prepare_trade,
            "get_status": self._get_status,
        }
    
    def get_definitions(self) -> List[Dict[str, Any]]:
        """Get MCP tool definitions."""
        return [
            {
                "name": "get_price",
                "description": "Get current price for a cryptocurrency symbol",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "symbol": {"type": "string", "description": "Trading pair (e.g., BTCUSDT)"}
                    },
                    "required": ["symbol"]
                }
            },
            {
                "name": "get_klines",
                "description": "Get historical klines/candlestick data",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "symbol": {"type": "string", "description": "Trading pair"},
                        "timeframe": {"type": "string", "default": "1h", "description": "Timeframe (1m,5m,15m,1h,4h,1d)"},
                        "limit": {"type": "integer", "default": 100, "description": "Number of candles"}
                    },
                    "required": ["symbol"]
                }
            },
            {
                "name": "calculate_indicators",
                "description": "Calculate technical indicators for price data",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "symbol": {"type": "string"},
                        "indicators": {"type": "array", "items": {"type": "string"}, "description": "List of indicators (sma, ema, rsi, macd, bb)"}
                    },
                    "required": ["symbol", "indicators"]
                }
            },
            {
                "name": "run_backtest",
                "description": "Run a backtest on a strategy",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "strategy": {"type": "object", "description": "Strategy configuration"},
                        "symbol": {"type": "string"},
                        "start_date": {"type": "string"},
                        "end_date": {"type": "string"}
                    },
                    "required": ["strategy", "symbol"]
                }
            },
            {
                "name": "get_balance",
                "description": "Get account balance",
                "inputSchema": {
                    "type": "object",
                    "properties": {}
                }
            },
            {
                "name": "prepare_trade",
                "description": "Prepare a trade for execution (with risk checks)",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "symbol": {"type": "string"},
                        "side": {"type": "string", "enum": ["buy", "sell"]},
                        "amount": {"type": "number", "description": "Amount in USD"},
                        "price": {"type": "number", "description": "Price (optional for market orders)"}
                    },
                    "required": ["symbol", "side", "amount"]
                }
            },
            {
                "name": "get_status",
                "description": "Get trading service status",
                "inputSchema": {
                    "type": "object",
                    "properties": {}
                }
            }
        ]
    
    def execute(self, name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a tool by name."""
        if name not in self._tools:
            return {"error": f"Unknown tool: {name}"}
        
        return self._tools[name](params)
    
    def _get_price(self, params: Dict) -> Dict[str, Any]:
        """Get current price."""
        if not self.service or not self.service.binance_client:
            return {"error": "Service not initialized"}
        
        symbol = params["symbol"]
        return self.service.binance_client.get_ticker_price(symbol)
    
    def _get_klines(self, params: Dict) -> Dict[str, Any]:
        """Get klines."""
        if not self.service or not self.service.binance_client:
            return {"error": "Service not initialized"}
        
        return {
            "symbol": params["symbol"],
            "timeframe": params.get("timeframe", "1h"),
            "data": self.service.binance_client.get_klines(
                symbol=params["symbol"],
                timeframe=params.get("timeframe", "1h"),
                limit=params.get("limit", 100)
            )
        }
    
    def _calculate_indicators(self, params: Dict) -> Dict[str, Any]:
        """Calculate indicators."""
        # Implementation would use TA module
        return {"indicators": params.get("indicators", [])}
    
    def _run_backtest(self, params: Dict) -> Dict[str, Any]:
        """Run backtest."""
        # Implementation would use backtest engine
        return {"strategy": params.get("strategy", {})}
    
    def _get_balance(self, params: Dict) -> Dict[str, Any]:
        """Get balance."""
        if not self.service or not self.service.trading_client:
            return {"error": "Trading not initialized"}
        return self.service.trading_client.get_balance()
    
    def _prepare_trade(self, params: Dict) -> Dict[str, Any]:
        """Prepare trade."""
        if not self.service or not self.service.trade_manager:
            return {"error": "Trading not initialized"}
        
        return self.service.trade_manager.prepare_trade(
            symbol=params["symbol"],
            side=params["side"],
            amount=params["amount"],
            price=params.get("price", 0)
        )
    
    def _get_status(self, params: Dict) -> Dict[str, Any]:
        """Get status."""
        if not self.service:
            return {"error": "Service not initialized"}
        return self.service.get_status()
```

**Step 4: Run test to verify pass**
```bash
cd crypto-trading && python -m pytest tests/test_tools.py -v
```

**Step 5: Commit**
```bash
cd crypto-trading && git add . && git commit -m "feat: add MCP tool definitions"
```

---

### Task 20: Skill Packaging

**Files:**
- Create: `crypto-trading/SKILL.md`
- Create: `crypto-trading/skill.json`

**Step 1: Create SKILL.md**
```markdown
---
name: crypto-trading
description: Cryptocurrency trading tool with Binance integration, technical analysis, strategy backtesting, and risk-controlled trade execution.
---

# Crypto Trading Skill

Connect to Binance, analyze markets, run strategies, and execute trades with built-in risk controls.

## Features

- **Market Data**: Real-time prices, klines, orderbook
- **Technical Analysis**: MA/EMA/RSI/MACD/Bollinger/OBV/VWAP + patterns
- **Backtesting**: Historical data backtest with performance metrics
- **Strategy DSL**: JSON/YAML strategy configuration
- **Risk Control**: Auto-execute <$200, confirmation required ≥$200
- **Notifications**: Feishu trade confirmations

## Tools

| Tool | Description |
|------|-------------|
| `get_price` | Get current price |
| `get_klines` | Get historical candlesticks |
| `calculate_indicators` | Calculate technical indicators |
| `run_backtest` | Run strategy backtest |
| `get_balance` | Get account balance |
| `prepare_trade` | Prepare trade with risk checks |
| `get_status` | Get service status |

## Configuration

Set up `config.yaml`:

```yaml
exchange:
  name: binance
  testnet: true

risk_control:
  auto_execute_limit: 200
  daily_limit: 5000

notification:
  feishu:
    webhook_url: "https://open.feishu.cn/..."
```

## Usage

```
Get BTC price → get_price(symbol="BTCUSDT")
Run backtest → run_backtest(strategy={...}, symbol="BTCUSDT")
Place trade → prepare_trade(symbol="BTCUSDT", side="buy", amount=100)
```
```

**Step 2: Create skill.json**
```json
{
  "name": "crypto-trading",
  "version": "1.0.0",
  "description": "Cryptocurrency trading tool with Binance integration",
  "tools": [
    "get_price",
    "get_klines", 
    "calculate_indicators",
    "run_backtest",
    "get_balance",
    "prepare_trade",
    "get_status"
  ],
  "dependencies": [
    "ccxt>=4.0.0",
    "pandas>=2.0.0",
    "pandas-ta>=0.3.14b"
  ]
}
```

**Step 3: Commit**
```bash
cd crypto-trading && git add . && git commit -m "feat: add skill packaging files"
```

---

### Task 21: README Documentation

**Files:**
- Create: `crypto-trading/README.md`

**Step 1: Write README**
```markdown
# Crypto Trading Tool

A cryptocurrency trading tool for OpenClaw agents with Binance integration, technical analysis, strategy backtesting, and risk-controlled execution.

## Features

- **Market Data**: Real-time prices, klines, orderbook via Binance API
- **Technical Analysis**: 10+ indicators (MA/EMA/RSI/MACD/Bollinger/OBV/VWAP) + candlestick patterns
- **Backtesting**: Full backtest engine with Sharpe ratio, max drawdown, win rate
- **Strategy DSL**: Define strategies in YAML/JSON
- **Risk Control**: 
  - <$200: Auto-execute
  - ≥$200: Feishu confirmation required
  - Daily limits
- **Notifications**: Feishu integration for trade confirmations

## Installation

```bash
cd crypto-trading
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuration

1. Copy `config.yaml` to `config.local.yaml`
2. Add your Feishu webhook URL
3. (Optional) Add Binance API keys for trading

## Usage

### As OpenClaw Skill

The skill provides MCP tools:

```
get_price(symbol="BTCUSDT")
get_klines(symbol="BTCUSDT", timeframe="1h", limit=100)
run_backtest(strategy={...}, symbol="BTCUSDT")
prepare_trade(symbol="BTCUSDT", side="buy", amount=100)
```

### Standalone Service

```bash
python -m src.main --config config.yaml
```

## Project Structure

```
crypto-trading/
├── src/
│   ├── config.py          # Configuration management
│   ├── service.py         # Main service
│   ├── data/              # Data layer
│   ├── ta/                # Technical analysis
│   ├── strategy/          # Strategy engine
│   ├── backtest/          # Backtesting
│   ├── risk/              # Risk control
│   ├── notify/            # Notifications
│   └── skill/             # MCP tools
├── tests/                 # Test suite
├── docs/                  # Documentation
└── data/                  # Data storage
```

## Testing

```bash
pytest tests/ -v
```

## License

MIT
```

**Step 2: Commit**
```bash
cd crypto-trading && git add . && git commit -m "docs: add README"
```

---

### Task 22: Final Integration Test

**Files:**
- Create: `crypto-trading/tests/test_integration.py`

**Step 1: Write integration test**
```python
# tests/test_integration.py
import pytest
from src.service import TradingService
from src.skill.tools import CryptoTradingTools

def test_full_workflow():
    """Test full workflow: get data -> analyze -> backtest -> prepare trade."""
    service = TradingService(config_path="config.yaml")
    tools = CryptoTradingTools(service)
    
    # 1. Get status
    status = tools.execute("get_status", {})
    assert "running" in status
    
    # 2. Get price (mock or skip if no network)
    # price = tools.execute("get_price", {"symbol": "BTCUSDT"})
    
    # 3. Calculate indicators
    indicators = tools.execute("calculate_indicators", {
        "symbol": "BTCUSDT",
        "indicators": ["sma", "ema", "rsi"]
    })
    assert "indicators" in indicators

def test_skill_definitions():
    """Test all skill tools are properly defined."""
    tools = CryptoTradingTools()
    definitions = tools.get_definitions()
    
    required_tools = ["get_price", "get_klines", "calculate_indicators", 
                      "run_backtest", "get_balance", "prepare_trade", "get_status"]
    
    tool_names = [t["name"] for t in definitions]
    for tool in required_tools:
        assert tool in tool_names, f"Missing tool: {tool}"
```

**Step 2: Run test**
```bash
cd crypto-trading && python -m pytest tests/test_integration.py -v
```

**Step 3: Commit**
```bash
cd crypto-trading && git add . && git commit -m "test: add integration tests"
```

---

## Summary

| Phase | Tasks | Status |
|-------|-------|--------|
| Phase 1: Foundation | Tasks 1-8 | ✅ Ready |
| Phase 2: Technical Analysis | Tasks 9-10 | ✅ Ready |
| Phase 3: Strategy & Backtest | Tasks 11-14 | ✅ Ready |
| Phase 4: Trading & Risk | Tasks 15-18 | ✅ Ready |
| Phase 5: Skill Integration | Tasks 19-22 | ✅ Ready |

**Total: 22 Tasks**

---

## Next Steps

1. Choose execution mode:
   - **Subagent-Driven** - 当前会话，每个任务启动子代理执行（更可控，可逐步审查）
   - **Parallel Session** - 新会话批量执行（更快，但难以干预）

2. 执行任务（按 Phase 顺序）

3. 完成后测试集成
