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
