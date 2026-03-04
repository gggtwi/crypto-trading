# Binance API 配置指南

## 1. 创建 Binance 账户

1. 访问 https://www.binance.com 注册账户
2. 完成 KYC 验证（如需真实交易）

## 2. 创建 API Key

### 生产环境
1. 登录 Binance -> 个人中心 -> API 管理
2. 点击 "创建 API"
3. 设置标签（如 "CryptoTradingBot"）
4. 完成安全验证
5. 保存 API Key 和 Secret Key

### 测试网络（推荐先使用）
1. 访问 https://testnet.binance.vision/
2. 使用 GitHub 或 Google 登录
3. 点击 "Generate HMAC_SHA256 Key"
4. 保存生成的 API Key 和 Secret Key

## 3. API 权限设置

**仅开启以下权限**:
- ✅ Enable Spot & Margin Trading
- ✅ Enable Reading
- ❌ Enable Withdrawals（不要开启！）
- ❌ Enable Futures（不要开启！）

## 4. 存储 API Key

### 方式 1: 使用加密存储（推荐）

```python
from src.data.crypto_storage import CryptoStorage

storage = CryptoStorage()

# 存储 API Key（自动加密）
storage.store_api_key(
    exchange="binance",
    api_key="your_api_key",
    api_secret="your_api_secret"
)

# 读取 API Key
keys = storage.get_api_key("binance")
print(keys["api_key"])
```

### 方式 2: 配置文件（注意安全）

编辑 `config.yaml`:

```yaml
exchange:
  name: binance
  testnet: true
  api_key: "your_api_key"
  api_secret: "your_api_secret"
```

### 方式 3: 环境变量

```bash
export BINANCE_API_KEY="your_api_key"
export BINANCE_API_SECRET="your_api_secret"
```

## 5. 验证 API 连接

```python
from src.data.binance_client import BinanceClient

# 测试网络
client = BinanceClient(testnet=True)
print(client.get_exchange_info())

# 使用 API Key
client = BinanceClient(
    api_key="your_key",
    api_secret="your_secret",
    testnet=True
)
print(client.get_balance())
```

## 安全建议

1. **永远不要开启提现权限**
2. **使用 IP 白名单**（在 API 设置中配置）
3. **定期更换 API Key**
4. **不要将 API Key 提交到 Git**
5. **先用测试网络验证策略**

## IP 白名单配置

1. 在 API 管理页面找到 "IP access restrictions"
2. 选择 "Restrict access to trusted IPs only"
3. 添加你的服务器 IP

## 故障排查

| 错误 | 原因 | 解决方案 |
|------|------|----------|
| Invalid API-key | Key 错误或未激活 | 检查 Key 是否正确 |
| Signature for this request is not valid | Secret 错误 | 检查 Secret 是否正确 |
| Timestamp for this request is outside of the recvWindow | 时间不同步 | 同步服务器时间 |
| API-key format invalid | 格式错误 | 检查 Key 格式 |
