#!/usr/bin/env python3
"""配置 Binance API Key"""

import os
import sys
import getpass
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data.crypto_storage import CryptoStorage

def main():
    print("=" * 50)
    print("Binance API Key 配置工具")
    print("=" * 50)
    print("\n请输入你的 Binance API Key")
    print("（输入不会显示在屏幕上）\n")
    
    api_key = getpass.getpass("API Key: ")
    api_secret = getpass.getpass("API Secret: ")
    
    if not api_key or not api_secret:
        print("❌ API Key 和 Secret 不能为空")
        return
    
    # 确认存储
    print(f"\n将加密存储以下信息:")
    print(f"  API Key: {api_key[:8]}...{api_key[-4:]}")
    print(f"  API Secret: {api_secret[:4]}...{api_secret[-4:]}")
    
    confirm = input("\n确认存储？(y/n): ")
    if confirm.lower() != 'y':
        print("已取消")
        return
    
    # 存储
    storage = CryptoStorage()
    storage.store_api_key("binance", api_key, api_secret)
    
    print("\n✅ API Key 已加密存储到 data/keys/encrypted_keys.json")
    print("\n提示: 现在可以运行 test_binance_api.py 验证连接")

if __name__ == "__main__":
    main()
