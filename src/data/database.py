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
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS strategies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                config TEXT NOT NULL,
                enabled BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS daily_limits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL UNIQUE,
                total_amount REAL DEFAULT 0,
                trade_count INTEGER DEFAULT 0
            )
        """)
        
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
