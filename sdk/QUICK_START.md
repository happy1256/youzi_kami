# Youzi Kami SDK 快速开始指南

本指南将帮助您在 5 分钟内完成 SDK 的接入和测试。

## 📋 前置准备

### 1. 启动服务器

```bash
cd youzi_kami
docker-compose up -d
```

### 2. 登录管理后台

访问：http://localhost:3001

- 账号：`admin`
- 密码：`admin123`

### 3. 创建应用

1. 进入"应用管理"页面
2. 点击"创建应用"
3. 输入应用名称（如：测试应用）
4. 记录生成的信息：
   - ✅ **App ID**
   - ✅ **App Secret**
   - ✅ **RSA 公钥**（可选，SDK 会自动获取）

### 4. 生成卡密

1. 进入"卡密管理"页面
2. 选择刚创建的应用
3. 选择卡密类型（如：day - 天卡）
4. 输入数量（如：10）
5. 点击"生成卡密"
6. 记录一个卡密代码用于测试

---

## 🐍 Python SDK 接入

### 步骤 1：安装依赖

```bash
cd sdk/python_sdk
pip install -r requirements.txt
```

### 步骤 2：修改配置

编辑 `sdk/examples/python_example.py`：

```python
APP_ID = "your_app_id_here"      # 替换为您的 App ID
APP_SECRET = "your_secret_here"  # 替换为您的 App Secret
SERVER_URL = "http://localhost:8000"
```

### 步骤 3：运行示例

```bash
cd sdk/examples
python python_example.py
```

### 步骤 4：输入卡密

程序会提示您输入卡密代码，粘贴刚才生成的卡密即可。

### 预期输出

```
============================================================
Youzi Kami Python SDK 示例
============================================================
设备 UUID: 123e4567-e89b-12d3-a456-426614174000
设备指纹: a1b2c3d4e5f6...

【步骤1】验证卡密
请输入卡密代码: XXXX-XXXX-XXXX
验证结果: {'success': True, 'message': '验证成功', ...}
✅ 验证成功！
   卡密类型: day
   到期时间: 2026-04-23T22:50:00

【步骤2】上报用户登录事件
上报结果: {'success': True, 'message': '事件上报成功'}

【步骤3】发送心跳（模拟每30秒一次）
  第 1 次心跳: {'success': True, 'message': '心跳成功'}
  第 2 次心跳: {'success': True, 'message': '心跳成功'}
  第 3 次心跳: {'success': True, 'message': '心跳成功'}

============================================================
示例完成！
============================================================
```

---

## 🌐 JavaScript SDK 接入

### 步骤 1：启动本地服务器

```bash
cd sdk/examples
python -m http.server 8080
```

### 步骤 2：打开浏览器

访问：http://localhost:8080/js_example.html

### 步骤 3：填写配置

在页面上填写：
- **App ID**: 从后台获取
- **App Secret**: 从后台获取
- **服务器地址**: http://localhost:8000

点击"初始化 SDK"按钮。

### 步骤 4：测试功能

1. **验证卡密**
   - 输入卡密代码
   - 点击"验证卡密"
   - 查看验证结果

2. **上报事件**
   - 输入事件类型（如：login）
   - 点击"上报事件"
   - 查看上报结果

3. **心跳保持**
   - 点击"开始心跳"
   - 观察实时日志
   - 点击"停止心跳"结束

### 预期效果

- ✅ 初始化成功后显示设备信息
- ✅ 验证成功显示卡密类型和到期时间
- ✅ 事件上报成功显示绿色提示
- ✅ 心跳日志实时更新

---

## 🔧 集成到您的项目

### Python 项目

```python
# 1. 复制 SDK 文件
cp sdk/python_sdk/youzi_kami.py your_project/

# 2. 安装依赖
pip install requests pycryptodome

# 3. 在您的代码中使用
from youzi_kami import YouziKamiSDK

sdk = YouziKamiSDK(
    app_id="your_app_id",
    app_secret="your_app_secret",
    server_url="http://your-server.com"
)

# 程序启动时验证
result = sdk.verify("USER_KAMI_CODE")
if not result["success"]:
    print(f"验证失败: {result['message']}")
    exit(1)

# 定期发送心跳
import threading
def heartbeat_loop():
    while True:
        sdk.heartbeat("USER_KAMI_CODE")
        time.sleep(30)

threading.Thread(target=heartbeat_loop, daemon=True).start()
```

### Web 项目

```html
<!-- 1. 引入 SDK -->
<script src="youzi-kami.js"></script>

<!-- 2. 初始化 -->
<script>
const sdk = new YouziKamiSDK({
  appId: 'your_app_id',
  appSecret: 'your_app_secret',
  serverUrl: 'http://your-server.com'
});

// 3. 用户登录时验证
async function onUserLogin(kamiCode) {
  const result = await sdk.verify(kamiCode);
  if (!result.success) {
    alert(`验证失败: ${result.message}`);
    return false;
  }
  
  // 验证成功，允许登录
  return true;
}

// 4. 定期发送心跳
setInterval(() => {
  sdk.heartbeat(currentUserKamiCode);
}, 30000);
</script>
```

---

## 📊 查看日志

### 管理后台查看

1. 登录管理后台
2. 进入"事件日志"页面
3. 可以看到：
   - 卡密激活记录
   - 卡密验证记录
   - 自定义事件上报
   - 心跳记录

### 数据库查询

```sql
-- 查看最近的日志
SELECT * FROM event_logs 
ORDER BY created_at DESC 
LIMIT 20;

-- 查看特定卡密的日志
SELECT * FROM event_logs 
WHERE kami_code = 'YOUR_KAMI_CODE'
ORDER BY created_at DESC;

-- 统计验证次数
SELECT 
  kami_code,
  COUNT(*) as verify_count,
  MAX(created_at) as last_verify
FROM event_logs
WHERE event_type = 'verify'
GROUP BY kami_code;
```

---

## ❓ 常见问题

### Q: 验证失败 "Invalid signature"

**A**: 检查 App Secret 是否正确，确保没有多余空格。

### Q: 验证失败 "Timestamp expired"

**A**: 检查系统时间是否同步，时间误差不能超过 60 秒。

### Q: JS SDK 报错 "crypto is not defined"

**A**: 确保使用 HTTPS 或 localhost，Web Crypto API 需要安全上下文。

### Q: 如何更换服务器地址？

**A**: 修改初始化时的 `server_url` 参数：

```python
# Python
sdk = YouziKamiSDK(
    app_id="...",
    app_secret="...",
    server_url="https://api.yourdomain.com"  # 修改这里
)
```

```javascript
// JavaScript
const sdk = new YouziKamiSDK({
  appId: '...',
  appSecret: '...',
  serverUrl: 'https://api.yourdomain.com'  // 修改这里
});
```

---

## 🎯 下一步

- 📖 阅读完整 [README.md](README.md) 了解更多功能
- 🔒 了解 [安全机制](README.md#安全机制)
- 🚀 查看 [部署说明](README.md#部署说明)
- 💡 参考 [API 文档](http://localhost:8000/docs)

---

**祝您接入顺利！** 🎉
