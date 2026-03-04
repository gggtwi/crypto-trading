import json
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
