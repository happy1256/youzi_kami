# Youzi Kami - 柚子卡密系统

一个功能完善的多租户卡密分发、验证、设备风控及行为数据上报系统。

## 📋 目录

- [系统架构](#系统架构)
- [核心功能](#核心功能)
- [技术栈](#技术栈)
- [快速开始](#快速开始)
- [SDK 接入指南](#sdk-接入指南)
  - [Python SDK](#python-sdk)
  - [JavaScript SDK](#javascript-sdk)
- [管理后台](#管理后台)
- [API 接口](#api-接口)
- [安全机制](#安全机制)
- [部署说明](#部署说明)
- [常见问题](#常见问题)

---

## 系统架构

```
┌─────────────────────────────────────────────────────┐
│                  客户端应用                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐          │
│  │Python App│  │Web App   │  │Mobile App│          │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘          │
│       │              │             │                 │
│       └──────────────┼─────────────┘                 │
│                      │                               │
│              Youzi Kami SDK                          │
│         (加密 + 签名 + 通信)                         │
└──────────────────────┼──────────────────────────────┘
                       │ HTTPS
┌──────────────────────┼──────────────────────────────┐
│              FastAPI 后端服务                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐          │
│  │认证授权  │  │卡密验证  │  │行为日志  │          │
│  └──────────┘  └──────────┘  └──────────┘          │
└──────────┬───────────┬──────────┬──────────────────┘
           │           │          │
    ┌──────┴───┐ ┌────┴───┐ ┌───┴──────┐
    │  MySQL   │ │ Redis  │ │ 管理后台  │
    │  数据库  │ │ 缓存   │ │ Vue3     │
    └──────────┘ └────────┘ └──────────┘
```

---

## 核心功能

### ✅ 已实现功能

1. **多租户支持**
   - 应用级隔离（app_id）
   - 独立 RSA 密钥对
   - 独立的卡密池

2. **卡密管理**
   - 批量生成卡密
   - 多种类型：天卡、月卡、永久卡、积分卡
   - 卡密状态管理：未使用、已激活、已冻结
   - 设备绑定（首次激活自动绑定）

3. **设备风控**
   - 设备指纹生成（硬件特征码）
   - 设备绑定验证
   - IP 地址记录
   - 风险等级评估

4. **行为日志**
   - 卡密激活日志
   - 卡密验证日志
   - 管理员登录日志
   - 自定义事件上报
   - 心跳保持

5. **安全管理**
   - RSA + AES 混合加密
   - 请求签名验证
   - 防重放攻击（timestamp + nonce）
   - IP 限流（每分钟最多5次）
   - 账号锁定（连续失败3次锁定10分钟）
   - 登录日志审计

6. **管理后台**
   - 应用管理（创建/删除/启用/禁用）
   - 卡密管理（生成/查询/冻结）
   - 设备管理
   - 事件日志查询
   - 管理员账号管理

---

## 技术栈

### 后端
- **框架**: FastAPI 0.109.0
- **ORM**: SQLModel 0.0.14
- **数据库**: MySQL 8.0
- **缓存**: Redis 7.x
- **加密**: PyCryptodome (RSA + AES)
- **认证**: JWT (python-jose)
- **密码哈希**: SHA256 + Salt

### 前端
- **框架**: Vue 3.x (Composition API)
- **构建工具**: Vite 8.x
- **UI 组件**: Element Plus
- **路由**: Vue Router 4.x
- **状态管理**: Pinia
- **HTTP 客户端**: Axios

### 部署
- **容器化**: Docker + Docker Compose
- **反向代理**: Nginx (可选)

---

## 快速开始

### 环境要求

- Python 3.10+
- Docker & Docker Compose
- Node.js 16+ (仅开发前端时需要)

### 一键启动

```bash
# 进入项目目录
cd youzi_kami

# 启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f fastapi
```

### 访问地址

- **管理后台**: http://localhost:3001
  - 默认账号: `admin`
  - 默认密码: `admin123`

- **API 文档**: http://localhost:8000/docs

---

## SDK 接入指南

### Python SDK

#### 1. 安装依赖

```bash
cd sdk/python_sdk
pip install -r requirements.txt
```

#### 2. 基本使用

```python
from youzi_kami import YouziKamiSDK

# 初始化 SDK
sdk = YouziKamiSDK(
    app_id="your_app_id",
    app_secret="your_app_secret",
    server_url="http://localhost:8000"
)

# 验证卡密
result = sdk.verify("KAMI_CODE_123")
if result["success"]:
    print(f"✅ 验证成功！类型: {result['kami_type']}")
else:
    print(f"❌ 验证失败: {result['message']}")

# 上报事件
sdk.report_event(
    kami_code="KAMI_CODE_123",
    event_type="login",
    extra_data={"username": "test_user"}
)

# 发送心跳
sdk.heartbeat("KAMI_CODE_123")
```

#### 3. 完整示例

运行示例程序：

```bash
cd sdk/examples
python python_example.py
```

示例功能：
- ✅ 卡密验证
- ✅ 行为上报
- ✅ 心跳保持

---

### JavaScript SDK

#### 1. 引入 SDK

**方式一：直接引入**

```html
<script src="youzi-kami.js"></script>
```

**方式二：NPM 安装**（待发布）

```bash
npm install youzi-kami-sdk
```

```javascript
import YouziKamiSDK from 'youzi-kami-sdk';
```

#### 2. 基本使用

```javascript
// 初始化 SDK
const sdk = new YouziKamiSDK({
  appId: 'your_app_id',
  appSecret: 'your_app_secret',
  serverUrl: 'http://localhost:8000'
});

// 验证卡密
const result = await sdk.verify('KAMI_CODE_123');
if (result.success) {
  console.log(`✅ 验证成功！类型: ${result.kami_type}`);
} else {
  console.log(`❌ 验证失败: ${result.message}`);
}

// 上报事件
await sdk.reportEvent('KAMI_CODE_123', 'login', {
  username: 'test_user'
});

// 发送心跳
await sdk.heartbeat('KAMI_CODE_123');
```

#### 3. 完整示例

打开浏览器访问：

```bash
# 启动本地服务器
cd sdk/examples
python -m http.server 8080

# 访问
open http://localhost:8080/js_example.html
```

示例功能：
- ✅ 可视化配置界面
- ✅ 卡密验证
- ✅ 行为上报
- ✅ 实时心跳日志
- ✅ 设备信息展示

---

## 管理后台

### 功能模块

#### 1. 应用管理
- 创建新应用（自动生成 app_id、app_secret、RSA 密钥对）
- 查看应用详情（包含密钥信息）
- 启用/禁用应用
- **删除应用**（级联删除关联的卡密和设备）

#### 2. 卡密管理
- 批量生成卡密（支持选择类型和数量）
- 查看卡密列表（支持按状态筛选）
- 显示激活时间和到期时间
- 冻结卡密

#### 3. 设备管理
- 查看设备列表
- 设备风险评估
- 设备封禁

#### 4. 事件日志
- 查看所有事件日志
- 按类型筛选（管理员登录、卡密激活、卡密验证、心跳）
- 按状态筛选（成功/失败）
- 按应用ID筛选
- 分页展示
- 查看详细信息

#### 5. 账号管理
- 创建管理员账号
- 编辑账号信息
- 重置密码
- 启用/禁用账号
- 删除账号

---

## API 接口

### 认证接口

#### 管理员登录
```
POST /api/v1/admin/login
参数: username, password
返回: { token, expires_in }
```

### 应用管理

#### 创建应用
```
POST /api/v1/admin/apps
参数: name
返回: { app_id, app_secret, rsa_public_key }
```

#### 获取应用列表
```
GET /api/v1/admin/apps
返回: [{ id, app_id, name, status }]
```

#### 删除应用
```
DELETE /api/v1/admin/apps/{app_id}
返回: { message: "应用已删除，同时删除了 X 个卡密和 Y 个设备记录" }
```

### 卡密管理

#### 批量生成卡密
```
POST /api/v1/admin/kamis/batch
参数: app_id, kami_type, count
返回: { codes: [...] }
```

#### 获取卡密列表
```
GET /api/v1/admin/kamis?app_id=xxx&status=unused&page=1&page_size=20
返回: { total, items: [...] }
```

#### 冻结卡密
```
PUT /api/v1/admin/kamis/{kami_code}/freeze
```

### SDK 接口

#### 卡密验证
```
POST /api/v1/sdk/verify
Body: { encrypted_data: "..." }
返回: { success, message, kami_type, expire_time }
```

#### 行为上报
```
POST /api/v1/sdk/report
Body: { encrypted_data: "..." }
返回: { success, message }
```

---

## 安全机制

### 1. 数据传输加密

**混合加密方案**：
```
客户端                          服务器
  │                               │
  │  1. 生成随机 AES 密钥         │
  │  2. AES 加密业务数据          │
  │  3. RSA 加密 AES 密钥         │
  │  4. 生成签名 (SHA256)         │
  │  ─── 发送加密数据 ──────────► │
  │                               │ 5. RSA 解密 AES 密钥
  │                               │ 6. AES 解密业务数据
  │                               │ 7. 验证签名
```

### 2. 防重放攻击

每个请求包含：
- `timestamp`: Unix 时间戳
- `nonce`: 随机字符串
- `signature`: HMAC-SHA256 签名

服务器验证：
- 时间戳在 60 秒内有效
- Nonce 未使用过（Redis 缓存 60 秒）
- 签名正确

### 3. 风控策略

| 风控措施 | 阈值 | 锁定时长 | 说明 |
|---------|------|---------|------|
| IP 限流 | 5次/分钟 | 1分钟 | 防止自动化攻击 |
| 账号锁定 | 3次失败 | 10分钟 | 防止暴力破解 |
| 设备绑定 | 首次激活 | 永久 | 禁止多设备使用 |

### 4. 日志审计

所有关键操作都会记录：
- 管理员登录（成功/失败）
- 卡密激活
- 卡密验证
- 设备变更

日志保留 30 天，自动清理。

---

## 部署说明

### Docker 部署（推荐）

#### 1. 配置文件

编辑 `docker-compose.yml`：

```yaml
version: '3.8'

services:
  mysql:
    environment:
      MYSQL_ROOT_PASSWORD: your_password  # 修改密码
  
  redis:
    # 无需修改
  
  fastapi:
    environment:
      DATABASE_URL: mysql+pymysql://root:your_password@mysql:3306/youzi_kami
      REDIS_URL: redis://redis:6379/0
      SECRET_KEY: your-secret-key-change-this  # 修改密钥
```

#### 2. 启动服务

```bash
docker-compose up -d
```

#### 3. 初始化数据库

数据库会在首次启动时自动初始化。

#### 4. 访问系统

- 管理后台: http://localhost:3001
- API 文档: http://localhost:8000/docs

### 生产环境部署

#### Ubuntu 服务器示例

```bash
# 1. 安装 Docker
curl -fsSL https://get.docker.com | sh

# 2. 克隆项目
git clone <repository-url>
cd youzi_kami

# 3. 配置环境变量
cp .env.example .env
vim .env  # 修改配置

# 4. 启动服务
docker-compose up -d

# 5. 配置 Nginx（可选）
sudo apt install nginx
sudo cp nginx.conf /etc/nginx/sites-available/youzi-kami
sudo ln -s /etc/nginx/sites-available/youzi-kami /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## 常见问题

### Q1: 如何获取 app_id 和 app_secret？

A: 登录管理后台 → 应用管理 → 创建应用，系统会自动生成并显示这些信息。

### Q2: 卡密验证失败怎么办？

A: 检查以下几点：
1. 卡密代码是否正确
2. 卡密是否已被使用或冻结
3. 设备是否与首次激活的设备一致
4. 网络连接是否正常
5. 查看服务器日志排查具体错误

### Q3: 如何更换绑定的设备？

A: 目前不支持解绑设备。如需更换设备，请：
1. 冻结旧卡密
2. 生成新卡密
3. 在新设备上激活

### Q4: 日志保存多久？

A: 默认保存 30 天，每天凌晨 2 点自动清理过期日志。可通过修改 `task_clean_logs.py` 调整保留期限。

### Q5: 如何备份数据？

```bash
# 备份 MySQL
docker exec youzi_kami_mysql mysqldump -u root -p youzi_kami > backup.sql

# 备份 Redis
docker exec youzi_kami_redis redis-cli SAVE
docker cp youzi_kami_redis:/data/dump.rdb ./dump.rdb
```

### Q6: 忘记密码怎么办？

```bash
# 重置 admin 密码
docker exec youzi_kami_mysql mysql -u root -p youzi_kami \
  -e "UPDATE admin_users SET password_hash='新密码哈希' WHERE username='admin';"
```

或使用脚本：
```bash
python reset_admin_password.py
```

---

## 项目结构

```
youzi_kami/
├── docker-compose.yml          # Docker 编排文件
├── Dockerfile                   # FastAPI 镜像构建
├── init.sql                     # 数据库初始化脚本
├── main.py                      # FastAPI 入口
├── models.py                    # 数据模型
├── database.py                  # 数据库连接
├── redis_client.py             # Redis 客户端
├── crypto.py                    # 加密工具
├── config.py                    # 配置管理
├── dependencies.py             # 依赖注入
├── routes_admin.py             # 管理后台接口
├── routes_sdk.py               # SDK 接口
├── task_clean_logs.py          # 日志清理任务
├── admin/                       # 管理后台前端
│   ├── src/
│   │   ├── views/              # 页面组件
│   │   ├── api/                # API 调用
│   │   └── router/             # 路由配置
│   └── package.json
├── sdk/                         # SDK 目录
│   ├── python_sdk/             # Python SDK
│   │   └── youzi_kami.py
│   ├── js_sdk/                 # JavaScript SDK
│   │   └── youzi-kami.js
│   └── examples/               # 示例代码
│       ├── python_example.py
│       └── js_example.html
└── README.md                    # 本文档
```

---

## 更新日志

### v1.0.0 (2026-04-22)

**核心功能**
- ✅ 多租户卡密系统
- ✅ RSA + AES 混合加密
- ✅ 设备指纹绑定
- ✅ 行为日志记录
- ✅ 管理后台（Vue3 + Element Plus）
- ✅ Python SDK
- ✅ JavaScript SDK
- ✅ Docker 一键部署

**安全特性**
- ✅ IP 限流
- ✅ 账号锁定
- ✅ 防重放攻击
- ✅ 请求签名验证

**管理功能**
- ✅ 应用管理（创建/删除）
- ✅ 卡密管理（生成/冻结）
- ✅ 设备管理
- ✅ 事件日志查询
- ✅ 管理员账号管理

---

## 许可证

MIT License

---

## 联系方式

如有问题或建议，请提交 Issue 或联系开发者。

**祝您使用愉快！** 🎉
