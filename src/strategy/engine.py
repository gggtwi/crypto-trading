import pandas as pd
from typing import Optional, Dict, Any
from .models import StrategyConfig
from ..ta.indicators import TechnicalIndicators

class StrategyEngine:
    """Execute trading strategies on market data."""
    
    def __init__(self):
        self.indicator_funcs = {
            "sma": TechnicalIndicators.sma,
            "ema": TechnicalIndicators.ema,
            "rsi": TechnicalIndicators.rsi,
        }
    
    def prepare_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add common indicators to dataframe."""
        df = df.copy()
        
        # Add SMAs
        df["sma_10"] = TechnicalIndicators.sma(df["close"], 10)
        df["sma_20"] = TechnicalIndicators.sma(df["close"], 20)
        df["sma_50"] = TechnicalIndicators.sma(df["close"], 50)
        
        # Add EMAs
        df["ema_12"] = TechnicalIndicators.ema(df["close"], 12)
        df["ema_26"] = TechnicalIndicators.ema(df["close"], 26)
        
        # Add RSI
        df["rsi_14"] = TechnicalIndicators.rsi(df["close"], 14)
        
        # Add MACD
        macd, signal, hist = TechnicalIndicators.macd(df["close"])
        df["macd"] = macd
        df["macd_signal"] = signal
        df["macd_hist"] = hist
        
        # Add Bollinger Bands
        upper, middle, lower = TechnicalIndicators.bollinger_bands(df["close"])
        df["bb_upper"] = upper
        df["bb_middle"] = middle
        df["bb_lower"] = lower
        
        return df
    
    def evaluate_condition(self, condition: str, row: pd.Series) -> bool:
        """Evaluate a condition against a data row."""
        try:
            # Create safe evaluation context
            context = {
                "close": row.get("close", 0),
                "open": row.get("open", 0),
                "high": row.get("high", 0),
                "low": row.get("low", 0),
                "volume": row.get("volume", 0),
                "sma_10": row.get("sma_10", 0),
                "sma_20": row.get("sma_20", 0),
                "sma_50": row.get("sma_50", 0),
                "ema_12": row.get("ema_12", 0),
                "ema_26": row.get("ema_26", 0),
                "rsi": row.get("rsi_14", 50),
                "rsi_14": row.get("rsi_14", 50),
                "macd": row.get("macd", 0),
                "macd_signal": row.get("macd_signal", 0),
                "macd_hist": row.get("macd_hist", 0),
                "bb_upper": row.get("bb_upper", 0),
                "bb_middle": row.get("bb_middle", 0),
                "bb_lower": row.get("bb_lower", 0),
            }
            
            result = eval(condition, {"__builtins__": {}}, context)
            return bool(result)
        except Exception:
            return False
    
    def generate_signal(self, strategy: StrategyConfig, df: pd.DataFrame) -> Optional[Dict[str, Any]]:
        """Generate trading signal based on strategy."""
        df = self.prepare_indicators(df)
        last_row = df.iloc[-1]
        
        if self.evaluate_condition(strategy.entry.condition, last_row):
            return {
                "strategy": strategy.name,
                "symbol": strategy.symbol,
                "action": strategy.entry.action.value,
                "amount": strategy.entry.amount,
                "price": last_row["close"],
                "timestamp": last_row.get("timestamp", 0),
                "condition_met": strategy.entry.condition
            }
        
        return None
