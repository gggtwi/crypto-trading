import pytest
import json
from src.notify.feishu import FeishuNotifier, TradeConfirmationCard

def test_build_confirmation_card():
    """Test building trade confirmation card."""
    card = TradeConfirmationCard(
        trade_id=123,
        symbol="BTCUSDT",
        side="BUY",
        amount=200.0,
        price=50000.0
    )
    
    card_json = card.to_json()
    card_dict = json.loads(card_json)
    
    assert "elements" in card_dict
    # Check that card contains trade details
    card_str = json.dumps(card_dict)
    assert "BTCUSDT" in card_str
    assert "BUY" in card_str

def test_notifier_without_webhook():
    """Test notifier without webhook URL."""
    notifier = FeishuNotifier(webhook_url="")
    result = notifier.send_message("test")
    assert result is False

def test_notifier_with_invalid_webhook():
    """Test notifier with invalid webhook."""
    notifier = FeishuNotifier(webhook_url="https://invalid-url")
    result = notifier.send_message("test")
    assert result is False  # Should fail gracefully

def test_trade_notification():
    """Test trade notification building."""
    notifier = FeishuNotifier(webhook_url="")
    # Just verify it doesn't crash
    result = notifier.send_trade_notification(
        symbol="BTCUSDT",
        side="BUY",
        amount=100.0,
        price=50000.0,
        status="completed"
    )
    assert result is False  # No webhook configured
