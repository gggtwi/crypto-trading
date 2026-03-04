import pandas as pd
import numpy as np
from typing import Tuple, Union, Dict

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
    def _get_hlc(df: Union[pd.DataFrame, pd.Series], name: str) -> pd.Series:
        """Helper to extract high/low/close from DataFrame or return Series."""
        if isinstance(df, pd.DataFrame):
            return df[name]
        return df
    
    # ==================== Extended Indicators ====================
    
    @staticmethod
    def atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Average True Range.
        
        Args:
            df: DataFrame with 'high', 'low', 'close' columns
            period: ATR period (default 14)
        
        Returns:
            ATR as pd.Series
        """
        high = df['high']
        low = df['low']
        close = df['close']
        
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean()
        
        return atr
    
    @staticmethod
    def stochastic(df: pd.DataFrame, k_period: int = 14, d_period: int = 3) -> Dict[str, pd.Series]:
        """Stochastic Oscillator.
        
        Args:
            df: DataFrame with 'high', 'low', 'close' columns
            k_period: %K period (default 14)
            d_period: %D period (default 3)
        
        Returns:
            Dict with 'k' and 'd' Series
        """
        low_min = df['low'].rolling(window=k_period).min()
        high_max = df['high'].rolling(window=k_period).max()
        
        k = 100 * (df['close'] - low_min) / (high_max - low_min)
        d = k.rolling(window=d_period).mean()
        
        return {'k': k, 'd': d}
    
    @staticmethod
    def adx(df: pd.DataFrame, period: int = 14) -> Dict[str, pd.Series]:
        """Average Directional Index.
        
        Args:
            df: DataFrame with 'high', 'low', 'close' columns
            period: ADX period (default 14)
        
        Returns:
            Dict with 'adx', 'plus_di', 'minus_di' Series
        """
        high = df['high']
        low = df['low']
        close = df['close']
        
        # Calculate True Range
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        
        # Calculate Directional Movement
        up = high - high.shift()
        down = low.shift() - low
        
        plus_dm = up.where((up > down) & (up > 0), 0)
        minus_dm = down.where((down > up) & (down > 0), 0)
        
        # Smoothed TR and DM
        atr = tr.rolling(window=period).mean()
        plus_dm_smooth = plus_dm.rolling(window=period).mean()
        minus_dm_smooth = minus_dm.rolling(window=period).mean()
        
        # Directional Indicators
        plus_di = 100 * (plus_dm_smooth / atr)
        minus_di = 100 * (minus_dm_smooth / atr)
        
        # Directional Index
        dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
        
        # Average Directional Index
        adx = dx.rolling(window=period).mean()
        
        return {'adx': adx, 'plus_di': plus_di, 'minus_di': minus_di}
    
    @staticmethod
    def cci(df: pd.DataFrame, period: int = 20) -> pd.Series:
        """Commodity Channel Index.
        
        Args:
            df: DataFrame with 'high', 'low', 'close' columns
            period: CCI period (default 20)
        
        Returns:
            CCI as pd.Series
        """
        tp = (df['high'] + df['low'] + df['close']) / 3
        ma = tp.rolling(window=period).mean()
        md = tp.rolling(window=period).apply(lambda x: np.abs(x - x.mean()).mean())
        
        cci = (tp - ma) / (0.015 * md)
        return cci
    
    @staticmethod
    def ichimoku(df: pd.DataFrame) -> Dict[str, pd.Series]:
        """Ichimoku Cloud.
        
        Args:
            df: DataFrame with 'high', 'low', 'close' columns
        
        Returns:
            Dict with 'tenkan_sen', 'kijun_sen', 'senkou_span_a', 
                  'senkou_span_b', 'chikou_span' Series
        """
        high = df['high']
        low = df['low']
        close = df['close']
        
        # Tenkan-sen (Conversion Line): 9-period
        tenkan_sen = (high.rolling(window=9).max() + low.rolling(window=9).min()) / 2
        
        # Kijun-sen (Base Line): 26-period
        kijun_sen = (high.rolling(window=26).max() + low.rolling(window=26).min()) / 2
        
        # Senkou Span A (Leading Span A): (Tenkan + Kijun) / 2, shifted forward 26
        senkou_span_a = ((tenkan_sen + kijun_sen) / 2).shift(26)
        
        # Senkou Span B (Leading Span B): 52-period, shifted forward 26
        senkou_span_b = ((high.rolling(window=52).max() + low.rolling(window=52).min()) / 2).shift(26)
        
        # Chikou Span (Lagging Span): Close shifted back 26
        chikou_span = close.shift(-26)
        
        return {
            'tenkan_sen': tenkan_sen,
            'kijun_sen': kijun_sen,
            'senkou_span_a': senkou_span_a,
            'senkou_span_b': senkou_span_b,
            'chikou_span': chikou_span
        }
    
    @staticmethod
    def williams_r(df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Williams %R.
        
        Args:
            df: DataFrame with 'high', 'low', 'close' columns
            period: Williams %R period (default 14)
        
        Returns:
            Williams %R as pd.Series (range -100 to 0)
        """
        high_max = df['high'].rolling(window=period).max()
        low_min = df['low'].rolling(window=period).min()
        
        wr = -100 * (high_max - df['close']) / (high_max - low_min)
        return wr
    
    @staticmethod
    def mfi(df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Money Flow Index.
        
        Args:
            df: DataFrame with 'high', 'low', 'close', 'volume' columns
            period: MFI period (default 14)
        
        Returns:
            MFI as pd.Series (range 0 to 100)
        """
        tp = (df['high'] + df['low'] + df['close']) / 3
        mf = tp * df['volume']
        
        positive_mf = mf.where(tp > tp.shift(), 0)
        negative_mf = mf.where(tp < tp.shift(), 0)
        
        positive_sum = positive_mf.rolling(window=period).sum()
        negative_sum = negative_mf.rolling(window=period).sum()
        
        mfi = 100 * positive_sum / (positive_sum + negative_sum)
        return mfi
