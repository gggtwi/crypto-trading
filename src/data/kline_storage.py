import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from pathlib import Path
from typing import Optional, List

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
