# 飞书机器人配置指南

## 创建飞书自定义机器人

### 步骤 1: 创建群组

1. 在飞书中创建一个新群组（如 "交易通知群"）
2. 进入群设置 -> 群机器人 -> 添加机器人
3. 选择 "自定义机器人"

### 步骤 2: 获取 Webhook URL

1. 机器人创建后，复制 Webhook URL
2. URL 格式: `https://open.feishu.cn/open-apis/bot/v2/hook/xxxxxxxx`
3. 保存此 URL，稍后配置到 `config.yaml`

### 步骤 3: 配置签名（可选但推荐）

1. 在机器人设置中启用签名验证
2. 生成一个签名密钥
3. 将密钥保存到安全位置

### 步骤 4: 配置到 Crypto Trading Tool

编辑 `config.yaml`:

```yaml
notification:
  feishu_webhook: "https://open.feishu.cn/open-apis/bot/v2/hook/your-webhook-id"
  feishu_secret: ""  # 可选，签名密钥
```

## 消息类型

### 1. 文本消息
- 交易执行通知
- 错误警报
- 状态更新

### 2. 交互卡片
- 交易确认请求（带确认/拒绝按钮）
- 需要用户在飞书中点击确认

## 测试 Webhook

使用测试脚本验证配置:

```bash
cd crypto-trading
python scripts/test_feishu.py
```

或使用 skill 命令:

```python
from src.skill.interface import CryptoTradingSkill

skill = CryptoTradingSkill()
# 需要先配置 webhook
result = skill.bot.notifier.send_message("测试消息 - Crypto Trading Bot 已连接!")
print(result)
```

## 安全建议

1. **不要提交 Webhook URL 到 Git**
   - 已在 `.gitignore` 中排除 `config.yaml`
   
2. **使用环境变量**
   ```bash
   export FEISHU_WEBHOOK="your-webhook-url"
   ```

3. **启用签名验证**
   - 防止消息被伪造

## 故障排查

| 问题 | 解决方案 |
|------|----------|
| 消息未发送 | 检查 webhook URL 是否正确 |
| 403 错误 | Webhook 可能已失效，重新创建 |
| 卡片不显示 | 检查卡片 JSON 格式 |
