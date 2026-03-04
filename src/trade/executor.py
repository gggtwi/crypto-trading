import uuid
from datetime import datetime
from typing import Dict, Any, Optional
from dataclasses import dataclass
from ..config import Config
from ..data.binance_client import BinanceClient
from ..notify.feishu import FeishuNotifier
from ..risk.controller import RiskController


@dataclass
class PendingTrade:
    trade_id: str
    symbol: str
    side: str
    amount: float
    price: Optional[float]
    status: str = "pending"
    created_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()


class TradeExecutor:
    """Execute trades with safety controls."""
    
    def __init__(self, config: Config, client: BinanceClient,
                 notifier: FeishuNotifier, paper: bool = True):
        self.config = config
        self.client = client
        self.notifier = notifier
        self.paper = paper
        self.risk_controller = RiskController(config.risk_control)
        self._positions: Dict[str, float] = {}
        self._pending_trades: Dict[str, PendingTrade] = {}
        self._trade_counter = 0
    
    def execute(self, symbol: str, side: str, amount: float, 
                price: Optional[float] = None) -> Dict[str, Any]:
        """Execute a trade."""
        # Check risk controls
        risk_check = self.risk_controller.check_trade(amount)
        
        if not risk_check["allowed"]:
            return {
                "status": "rejected",
                "reason": risk_check["reason"],
                "trade_id": None
            }
        
        self._trade_counter += 1
        trade_id = f"T{self._trade_counter:06d}"
        
        # Paper trading
        if self.paper:
            return self._execute_paper(trade_id, symbol, side, amount, price)
        
        # Live trading - check if confirmation needed
        if risk_check["requires_confirmation"]:
            return self._create_pending_trade(trade_id, symbol, side, amount, price)
        
        return self._execute_live(trade_id, symbol, side, amount, price)
    
    def _execute_paper(self, trade_id: str, symbol: str, side: str, 
                       amount: float, price: Optional[float]) -> Dict[str, Any]:
        """Execute paper trade."""
        # Update position
        if side.lower() == "buy":
            self._positions[symbol] = self._positions.get(symbol, 0) + amount
        else:
            self._positions[symbol] = self._positions.get(symbol, 0) - amount
        
        self.risk_controller.update_daily_total(amount)
        
        return {
            "status": "success",
            "mode": "paper",
            "trade_id": trade_id,
            "symbol": symbol,
            "side": side,
            "amount": amount,
            "price": price,
            "requires_confirmation": False
        }
    
    def _execute_live(self, trade_id: str, symbol: str, side: str,
                      amount: float, price: Optional[float]) -> Dict[str, Any]:
        """Execute live trade."""
        try:
            order = self.client.create_order(
                symbol=symbol,
                side=side,
                order_type="market",
                amount=amount,
                price=price
            )
            
            self.risk_controller.update_daily_total(amount)
            
            # Send notification
            self.notifier.send_trade_notification(
                symbol=symbol,
                side=side,
                amount=amount,
                price=order.get("price", price or 0),
                status="completed"
            )
            
            return {
                "status": "success",
                "mode": "live",
                "trade_id": trade_id,
                "symbol": symbol,
                "side": side,
                "amount": amount,
                "order_id": order.get("id"),
                "requires_confirmation": False
            }
        except Exception as e:
            return {
                "status": "failed",
                "trade_id": trade_id,
                "reason": str(e)
            }
    
    def _create_pending_trade(self, trade_id: str, symbol: str, side: str,
                               amount: float, price: Optional[float]) -> Dict[str, Any]:
        """Create pending trade for confirmation."""
        pending = PendingTrade(
            trade_id=trade_id,
            symbol=symbol,
            side=side,
            amount=amount,
            price=price
        )
        self._pending_trades[trade_id] = pending
        
        # Send confirmation request
        self.notifier.send_trade_confirmation(
            trade_id=int(trade_id[1:]),
            symbol=symbol,
            side=side,
            amount=amount,
            price=price or 0
        )
        
        return {
            "status": "pending",
            "trade_id": trade_id,
            "requires_confirmation": True,
            "message": "Trade requires confirmation"
        }
    
    def confirm_trade(self, trade_id: str) -> Dict[str, Any]:
        """Confirm a pending trade."""
        if trade_id not in self._pending_trades:
            return {"status": "error", "reason": "Trade not found"}
        
        pending = self._pending_trades.pop(trade_id)
        return self._execute_live(
            trade_id, pending.symbol, pending.side, 
            pending.amount, pending.price
        )
    
    def cancel_trade(self, trade_id: str) -> bool:
        """Cancel a pending trade."""
        if trade_id in self._pending_trades:
            del self._pending_trades[trade_id]
            return True
        return False
    
    def get_positions(self) -> Dict[str, float]:
        """Get current positions."""
        return self._positions.copy()
