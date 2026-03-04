#!/usr/bin/env python3
"""测试飞书通知功能"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.notify.feishu import FeishuNotifier, TradeConfirmationCard
from src.config import load_config

def test_text_message():
    """测试发送文本消息"""
    config = load_config()
    webhook = config.notification.feishu_webhook if hasattr(config, 'notification') else ""
    
    if not webhook:
        print("⚠️  未配置 Feishu Webhook")
        print("请在 config.yaml 中设置 notification.feishu_webhook")
        return False
    
    notifier = FeishuNotifier(webhook)
    result = notifier.send_message("🤖 Crypto Trading Bot 测试消息")
    
    if result:
        print("✅ 文本消息发送成功")
    else:
        print("❌ 文本消息发送失败")
    
    return result

def test_trade_notification():
    """测试交易通知"""
    config = load_config()
    webhook = config.notification.feishu_webhook if hasattr(config, 'notification') else ""
    
    if not webhook:
        print("⚠️  未配置 Feishu Webhook")
        return False
    
    notifier = FeishuNotifier(webhook)
    result = notifier.send_trade_notification(
        symbol="BTCUSDT",
        side="BUY",
        amount=100.0,
        price=50000.0,
        status="completed"
    )
    
    if result:
        print("✅ 交易通知发送成功")
    else:
        print("❌ 交易通知发送失败")
    
    return result

def test_confirmation_card():
    """测试确认卡片"""
    print("\n📋 确认卡片 JSON 示例:")
    card = TradeConfirmationCard(
        trade_id=123,
        symbol="BTCUSDT",
        side="BUY",
        amount=200.0,
        price=50000.0
    )
    print(card.to_json())
    return True

def main():
    print("=" * 50)
    print("Feishu 通知测试")
    print("=" * 50)
    
    # 测试卡片构建（不需要 webhook）
    test_confirmation_card()
    
    # 测试消息发送（需要配置 webhook）
    print("\n📡 测试消息发送...")
    test_text_message()
    test_trade_notification()

if __name__ == "__main__":
    main()
