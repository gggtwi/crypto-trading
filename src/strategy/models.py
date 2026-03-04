from pydantic import BaseModel, Field, validator
from typing import Optional
from enum import Enum


class ActionType(str, Enum):
    BUY = "buy"
    SELL = "sell"


class EntryConfig(BaseModel):
    condition: str
    action: ActionType
    amount: float = Field(gt=0)
    

class ExitConfig(BaseModel):
    take_profit: Optional[float] = Field(None, ge=0)
    stop_loss: Optional[float] = Field(None, ge=0)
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
            raise ValueError(f"Invalid timeframe: {v}. Allowed: {allowed}")
        return v
