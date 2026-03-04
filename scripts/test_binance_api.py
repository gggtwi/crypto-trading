#!/usr/bin/env python3
"""测试 Binance API 连接"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data.binance_client import BinanceClient
from src.data.crypto_storage import CryptoStorage

def test_public_api():
    """测试公共 API（无需 API Key）"""
    print("\n📡 测试公共 API...")
    
    client = BinanceClient(testnet=True)
    
    # 测试获取交易所信息
    try:
        info = client.get_exchange_info()
        print(f"✅ 已加载 {len(info)} 个交易对")
    except Exception as e:
        print(f"❌ 获取交易所信息失败: {e}")
        return False
    
    # 测试获取价格
    try:
        price = client.get_ticker_price("BTCUSDT")
        print(f"✅ BTCUSDT 当前价格: ${price['price']}")
    except Exception as e:
        print(f"❌ 获取价格失败: {e}")
        return False
    
    # 测试获取 K 线
    try:
        klines = client.get_klines("BTCUSDT", "1h", limit=5)
        print(f"✅ 获取到 {len(klines)} 根 K 线")
    except Exception as e:
        print(f"❌ 获取 K 线失败: {e}")
        return False
    
    return True

def test_encrypted_storage():
    """测试加密存储"""
    print("\n🔐 测试加密存储...")
    
    storage = CryptoStorage()
    
    # 测试存储（使用测试数据）
    test_key = "test_api_key_12345"
    test_secret = "test_api_secret_67890"
    
    storage.store_api_key("binance_test", test_key, test_secret)
    print("✅ API Key 已加密存储")
    
    # 测试读取
    keys = storage.get_api_key("binance_test")
    
    if keys["api_key"] == test_key and keys["api_secret"] == test_secret:
        print("✅ API Key 读取正确")
        return True
    else:
        print("❌ API Key 读取错误")
        return False

def test_private_api():
    """测试私有 API（需要 API Key）"""
    print("\n🔑 测试私有 API...")
    
    # 从加密存储读取
    storage = CryptoStorage()
    keys = storage.get_api_key("binance")
    
    if not keys:
        print("⚠️  未配置 Binance API Key")
        print("请先使用 storage.store_api_key() 存储 API Key")
        print("或设置环境变量 BINANCE_API_KEY 和 BINANCE_API_SECRET")
        return None
    
    client = BinanceClient(
        api_key=keys["api_key"],
        api_secret=keys["api_secret"],
        testnet=True
    )
    
    try:
        balance = client.get_balance()
        print("✅ 账户余额获取成功")
        # 显示非零余额
        for asset, amount in balance.items():
            if float(amount) > 0:
                print(f"   {asset}: {amount}")
        return True
    except Exception as e:
        print(f"❌ 获取余额失败: {e}")
        return False

def main():
    print("=" * 50)
    print("Binance API 连接测试")
    print("=" * 50)
    
    # 1. 测试公共 API
    public_ok = test_public_api()
    
    # 2. 测试加密存储
    storage_ok = test_encrypted_storage()
    
    # 3. 测试私有 API（可选）
    private_ok = test_private_api()
    
    print("\n" + "=" * 50)
    print("测试结果:")
    print(f"  公共 API: {'✅' if public_ok else '❌'}")
    print(f"  加密存储: {'✅' if storage_ok else '❌'}")
    print(f"  私有 API: {'✅' if private_ok else '⚠️ 未配置' if private_ok is None else '❌'}")
    print("=" * 50)

if __name__ == "__main__":
    main()
