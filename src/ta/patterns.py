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
    
    def _doji(self, df: pd.DataFrame) -> pd.Series:
        """Detect Doji pattern."""
        body = abs(df["close"] - df["open"])
        total_range = df["high"] - df["low"]
        # Avoid division by zero
        ratio = body / total_range.replace(0, np.nan)
        return (ratio < 0.1).fillna(False)
    
    def _hammer(self, df: pd.DataFrame) -> pd.Series:
        """Detect Hammer pattern."""
        body = abs(df["close"] - df["open"])
        lower_shadow = df.apply(self._lower_shadow, axis=1)
        upper_shadow = df.apply(self._upper_shadow, axis=1)
        
        return (
            (lower_shadow >= body * 2) &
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
