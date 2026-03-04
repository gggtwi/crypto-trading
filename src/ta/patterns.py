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
    
    # ============== Static Helper Methods ==============
    
    @staticmethod
    def _calc_body(df: pd.DataFrame) -> pd.Series:
        """Calculate candle body sizes."""
        return abs(df["close"] - df["open"])
    
    @staticmethod
    def _calc_upper_shadow(df: pd.DataFrame) -> pd.Series:
        """Calculate upper shadows."""
        return df["high"] - df[["open", "close"]].max(axis=1)
    
    @staticmethod
    def _calc_lower_shadow(df: pd.DataFrame) -> pd.Series:
        """Calculate lower shadows."""
        return df[["open", "close"]].min(axis=1) - df["low"]
    
    @staticmethod
    def _calc_avg_body(df: pd.DataFrame, period: int = 10) -> pd.Series:
        """Calculate average body size over period."""
        body = abs(df["close"] - df["open"])
        return body.rolling(window=period).mean()
    
    # ============== Static Methods for Pattern Detection ==============
    
    @staticmethod
    def doji(df: pd.DataFrame) -> pd.Series:
        """Detect Doji pattern (static method).
        
        Returns: Series with 0 (no pattern), 1 (bullish doji), -1 (bearish doji)
        """
        body = abs(df["close"] - df["open"])
        total_range = df["high"] - df["low"]
        ratio = body / total_range.replace(0, np.nan)
        is_doji = (ratio < 0.1).fillna(False)
        
        # Determine bullish/bearish based on trend context
        result = pd.Series(0, index=df.index)
        uptrend = df["close"] > df["close"].shift(5)
        downtrend = df["close"] < df["close"].shift(5)
        
        result[is_doji & uptrend] = -1  # Bearish doji in uptrend
        result[is_doji & downtrend] = 1  # Bullish doji in downtrend
        return result
    
    @staticmethod
    def hammer(df: pd.DataFrame) -> pd.Series:
        """Detect Hammer pattern (static method).
        
        Returns: Series with 0 (no pattern), 1 (bullish hammer), -1 (bearish hammer)
        """
        body = abs(df["close"] - df["open"])
        lower_shadow = df[["open", "close"]].min(axis=1) - df["low"]
        upper_shadow = df["high"] - df[["open", "close"]].max(axis=1)
        total_range = df["high"] - df["low"]
        
        # Hammer criteria
        is_hammer = (
            (lower_shadow >= body * 2) &
            (upper_shadow < body * 0.5) &
            (body > 0) &
            (lower_shadow > 0)
        ).fillna(False)
        
        result = pd.Series(0, index=df.index)
        # Hammer is bullish when appearing in downtrend
        downtrend = df["close"] < df["close"].shift(5)
        result[is_hammer & downtrend] = 1
        return result
    
    @staticmethod
    def shooting_star(df: pd.DataFrame) -> pd.Series:
        """Detect Shooting Star pattern (static method).
        
        Returns: Series with 0 (no pattern), 1 (pattern detected)
        """
        body = abs(df["close"] - df["open"])
        lower_shadow = df[["open", "close"]].min(axis=1) - df["low"]
        upper_shadow = df["high"] - df[["open", "close"]].max(axis=1)
        
        # Shooting star criteria
        is_shooting_star = (
            (upper_shadow >= body * 2) &
            (lower_shadow < body * 0.5) &
            (body > 0) &
            (upper_shadow > 0)
        ).fillna(False)
        
        result = pd.Series(0, index=df.index)
        # Shooting star is bearish when appearing in uptrend
        uptrend = df["close"] > df["close"].shift(5)
        result[is_shooting_star & uptrend] = -1
        return result
    
    @staticmethod
    def engulfing(df: pd.DataFrame) -> pd.Series:
        """Detect Engulfing pattern (static method).
        
        Returns: Series with 0 (no pattern), 1 (bullish engulfing), -1 (bearish engulfing)
        """
        # Bullish engulfing
        prev_bearish = df["close"].shift(1) < df["open"].shift(1)
        curr_bullish = df["close"] > df["open"]
        bullish_engulfing = (
            (df["open"] < df["close"].shift(1)) &
            (df["close"] > df["open"].shift(1))
        )
        is_bullish = (prev_bearish & curr_bullish & bullish_engulfing).fillna(False)
        
        # Bearish engulfing
        prev_bullish = df["close"].shift(1) > df["open"].shift(1)
        curr_bearish = df["close"] < df["open"]
        bearish_engulfing = (
            (df["open"] > df["close"].shift(1)) &
            (df["close"] < df["open"].shift(1))
        )
        is_bearish = (prev_bullish & curr_bearish & bearish_engulfing).fillna(False)
        
        result = pd.Series(0, index=df.index)
        result[is_bullish] = 1
        result[is_bearish] = -1
        return result
    
    @staticmethod
    def morning_star(df: pd.DataFrame) -> pd.Series:
        """Morning Star - 看涨反转形态
        
        Three-candle pattern:
        1. Long bearish candle
        2. Small body candle (gap down)
        3. Long bullish candle that closes above midpoint of first candle
        
        Returns: Series with 0 (no pattern), 1 (bullish pattern detected)
        """
        body1 = abs(df["close"].shift(2) - df["open"].shift(2))
        body2 = abs(df["close"].shift(1) - df["open"].shift(1))
        body3 = abs(df["close"] - df["open"])
        
        # First candle: bearish
        candle1_bearish = df["close"].shift(2) < df["open"].shift(2)
        
        # Second candle: small body, gaps down
        candle2_small = body2 < body1 * 0.5
        candle2_gaps_down = df["high"].shift(1) < df["close"].shift(2)
        
        # Third candle: bullish, closes above midpoint of first candle
        candle3_bullish = df["close"] > df["open"]
        midpoint1 = (df["open"].shift(2) + df["close"].shift(2)) / 2
        candle3_closes_above_mid = df["close"] > midpoint1
        candle3_long = body3 > body2 * 1.5
        
        is_morning_star = (
            candle1_bearish &
            candle2_small &
            candle3_bullish &
            candle3_closes_above_mid
        ).fillna(False)
        
        result = pd.Series(0, index=df.index)
        result[is_morning_star] = 1
        return result
    
    @staticmethod
    def evening_star(df: pd.DataFrame) -> pd.Series:
        """Evening Star - 看跌反转形态
        
        Three-candle pattern:
        1. Long bullish candle
        2. Small body candle (gap up)
        3. Long bearish candle that closes below midpoint of first candle
        
        Returns: Series with 0 (no pattern), -1 (bearish pattern detected)
        """
        body1 = abs(df["close"].shift(2) - df["open"].shift(2))
        body2 = abs(df["close"].shift(1) - df["open"].shift(1))
        body3 = abs(df["close"] - df["open"])
        
        # First candle: bullish
        candle1_bullish = df["close"].shift(2) > df["open"].shift(2)
        
        # Second candle: small body, gaps up
        candle2_small = body2 < body1 * 0.5
        candle2_gaps_up = df["low"].shift(1) > df["close"].shift(2)
        
        # Third candle: bearish, closes below midpoint of first candle
        candle3_bearish = df["close"] < df["open"]
        midpoint1 = (df["open"].shift(2) + df["close"].shift(2)) / 2
        candle3_closes_below_mid = df["close"] < midpoint1
        candle3_long = body3 > body2 * 1.5
        
        is_evening_star = (
            candle1_bullish &
            candle2_small &
            candle3_bearish &
            candle3_closes_below_mid
        ).fillna(False)
        
        result = pd.Series(0, index=df.index)
        result[is_evening_star] = -1
        return result
    
    @staticmethod
    def three_white_soldiers(df: pd.DataFrame) -> pd.Series:
        """Three White Soldiers - 三只白兵（看涨）
        
        Three consecutive bullish candles:
        - Each opens within the previous body
        - Each closes higher than the previous
        - Small or no upper shadows
        
        Returns: Series with 0 (no pattern), 1 (bullish pattern detected)
        """
        # All three candles are bullish
        candle1_bullish = df["close"].shift(2) > df["open"].shift(2)
        candle2_bullish = df["close"].shift(1) > df["open"].shift(1)
        candle3_bullish = df["close"] > df["open"]
        
        # Each closes higher
        closes_higher = (
            (df["close"].shift(1) > df["close"].shift(2)) &
            (df["close"] > df["close"].shift(1))
        )
        
        # Each opens within previous body
        opens_within_body = (
            (df["open"].shift(1) > df["open"].shift(2)) &
            (df["open"].shift(1) < df["close"].shift(2)) &
            (df["open"] > df["open"].shift(1)) &
            (df["open"] < df["close"].shift(1))
        )
        
        # Small upper shadows
        upper_shadow3 = df["high"] - df[["open", "close"]].max(axis=1)
        body3 = abs(df["close"] - df["open"])
        small_upper_shadow = upper_shadow3 < body3 * 0.3
        
        is_three_white = (
            candle1_bullish &
            candle2_bullish &
            candle3_bullish &
            closes_higher &
            opens_within_body &
            small_upper_shadow
        ).fillna(False)
        
        result = pd.Series(0, index=df.index)
        result[is_three_white] = 1
        return result
    
    @staticmethod
    def three_black_crows(df: pd.DataFrame) -> pd.Series:
        """Three Black Crows - 三只乌鸦（看跌）
        
        Three consecutive bearish candles:
        - Each opens within the previous body
        - Each closes lower than the previous
        - Small or no lower shadows
        
        Returns: Series with 0 (no pattern), -1 (bearish pattern detected)
        """
        # All three candles are bearish
        candle1_bearish = df["close"].shift(2) < df["open"].shift(2)
        candle2_bearish = df["close"].shift(1) < df["open"].shift(1)
        candle3_bearish = df["close"] < df["open"]
        
        # Each closes lower
        closes_lower = (
            (df["close"].shift(1) < df["close"].shift(2)) &
            (df["close"] < df["close"].shift(1))
        )
        
        # Each opens within previous body
        opens_within_body = (
            (df["open"].shift(1) < df["open"].shift(2)) &
            (df["open"].shift(1) > df["close"].shift(2)) &
            (df["open"] < df["open"].shift(1)) &
            (df["open"] > df["close"].shift(1))
        )
        
        # Small lower shadows
        lower_shadow3 = df[["open", "close"]].min(axis=1) - df["low"]
        body3 = abs(df["close"] - df["open"])
        small_lower_shadow = lower_shadow3 < body3 * 0.3
        
        is_three_black = (
            candle1_bearish &
            candle2_bearish &
            candle3_bearish &
            closes_lower &
            opens_within_body &
            small_lower_shadow
        ).fillna(False)
        
        result = pd.Series(0, index=df.index)
        result[is_three_black] = -1
        return result
    
    @staticmethod
    def harami(df: pd.DataFrame) -> pd.Series:
        """Harami - 孕线形态
        
        Two-candle pattern where:
        - First candle has a large body
        - Second candle's body is completely within the first candle's body
        
        Returns: Series with 0 (no pattern), 1 (bullish harami), -1 (bearish harami)
        """
        body1 = abs(df["close"].shift(1) - df["open"].shift(1))
        body2 = abs(df["close"] - df["open"])
        
        # First candle is larger
        first_larger = body1 > body2 * 1.5
        
        # Second candle body is within first candle body
        high1 = df[["open", "close"]].shift(1).max(axis=1)
        low1 = df[["open", "close"]].shift(1).min(axis=1)
        high2 = df[["open", "close"]].max(axis=1)
        low2 = df[["open", "close"]].min(axis=1)
        
        body2_within_body1 = (high2 < high1) & (low2 > low1)
        
        # Bullish harami: first bearish, second bullish
        first_bearish = df["close"].shift(1) < df["open"].shift(1)
        second_bullish = df["close"] > df["open"]
        is_bullish_harami = (first_larger & body2_within_body1 & first_bearish & second_bullish).fillna(False)
        
        # Bearish harami: first bullish, second bearish
        first_bullish = df["close"].shift(1) > df["open"].shift(1)
        second_bearish = df["close"] < df["open"]
        is_bearish_harami = (first_larger & body2_within_body1 & first_bullish & second_bearish).fillna(False)
        
        result = pd.Series(0, index=df.index)
        result[is_bullish_harami] = 1
        result[is_bearish_harami] = -1
        return result
    
    @staticmethod
    def piercing_line(df: pd.DataFrame) -> pd.Series:
        """Piercing Line - 刺透线（看涨）
        
        Two-candle bullish reversal pattern:
        1. First candle: long bearish
        2. Second candle: bullish, opens below previous low, closes above midpoint of first
        
        Returns: Series with 0 (no pattern), 1 (bullish pattern detected)
        """
        body1 = abs(df["close"].shift(1) - df["open"].shift(1))
        body2 = abs(df["close"] - df["open"])
        
        # First candle: bearish with large body
        candle1_bearish = df["close"].shift(1) < df["open"].shift(1)
        
        # Second candle: bullish
        candle2_bullish = df["close"] > df["open"]
        
        # Second opens below first's low
        opens_below_low = df["open"] < df["low"].shift(1)
        
        # Second closes above midpoint of first
        midpoint1 = (df["open"].shift(1) + df["close"].shift(1)) / 2
        closes_above_mid = df["close"] > midpoint1
        
        # But doesn't close above first's open (not engulfing)
        closes_below_open1 = df["close"] < df["open"].shift(1)
        
        is_piercing = (
            candle1_bearish &
            candle2_bullish &
            opens_below_low &
            closes_above_mid &
            closes_below_open1
        ).fillna(False)
        
        result = pd.Series(0, index=df.index)
        result[is_piercing] = 1
        return result
    
    @staticmethod
    def dark_cloud_cover(df: pd.DataFrame) -> pd.Series:
        """Dark Cloud Cover - 乌云盖顶（看跌）
        
        Two-candle bearish reversal pattern:
        1. First candle: long bullish
        2. Second candle: bearish, opens above previous high, closes below midpoint of first
        
        Returns: Series with 0 (no pattern), -1 (bearish pattern detected)
        """
        body1 = abs(df["close"].shift(1) - df["open"].shift(1))
        body2 = abs(df["close"] - df["open"])
        
        # First candle: bullish with large body
        candle1_bullish = df["close"].shift(1) > df["open"].shift(1)
        
        # Second candle: bearish
        candle2_bearish = df["close"] < df["open"]
        
        # Second opens above first's high
        opens_above_high = df["open"] > df["high"].shift(1)
        
        # Second closes below midpoint of first
        midpoint1 = (df["open"].shift(1) + df["close"].shift(1)) / 2
        closes_below_mid = df["close"] < midpoint1
        
        # But doesn't close below first's open (not engulfing)
        closes_above_open1 = df["close"] > df["open"].shift(1)
        
        is_dark_cloud = (
            candle1_bullish &
            candle2_bearish &
            opens_above_high &
            closes_below_mid &
            closes_above_open1
        ).fillna(False)
        
        result = pd.Series(0, index=df.index)
        result[is_dark_cloud] = -1
        return result
    
    @staticmethod
    def detect_all_patterns(df: pd.DataFrame) -> pd.DataFrame:
        """检测所有 K 线形态"""
        patterns = {
            'doji': CandlestickPatterns.doji(df),
            'hammer': CandlestickPatterns.hammer(df),
            'shooting_star': CandlestickPatterns.shooting_star(df),
            'engulfing': CandlestickPatterns.engulfing(df),
            # 新增形态
            'morning_star': CandlestickPatterns.morning_star(df),
            'evening_star': CandlestickPatterns.evening_star(df),
            'three_white_soldiers': CandlestickPatterns.three_white_soldiers(df),
            'three_black_crows': CandlestickPatterns.three_black_crows(df),
            'harami': CandlestickPatterns.harami(df),
            'piercing_line': CandlestickPatterns.piercing_line(df),
            'dark_cloud_cover': CandlestickPatterns.dark_cloud_cover(df),
        }
        return pd.DataFrame(patterns)
