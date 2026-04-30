# 登录加密功能 - Docker 部署指南

## 问题修复

之前 `.env` 文件使用了多行字符串格式（三引号），Docker Compose 不支持这种格式。
现已改为**单行格式**，使用 `\n` 表示换行符。

## 部署步骤

### 1. 在服务器上更新 .env 文件

SSH 连接到服务器：
```bash
ssh root@124.222.103.154
```

编辑 `.env` 文件：
```bash
cd /youzi/youzi_kami
nano .env
```

**删除**之前的多行密钥配置，**添加**以下单行配置：

```env
# 登录加密 RSA 密钥对（单行格式）
LOGIN_RSA_PRIVATE_KEY=-----BEGIN PRIVATE KEY-----
MIIEvAIBADANBgkqhkiG9w0BAQEFAASCBKYwggSiAgEAAoIBAQCwmDtDOdica5Fb
UtVjM3e8znD0Osft3THXis71W1XtOCJbtzURqknshsXcvFEkop69FoV7Kgc/DuTP
8qjlOxy617Xidpd/zLLVMHAgAnJh2zvgr0swZ3eWFMwaF/sed6fqhqHh3OLRcbp1z
jWwJUzesaaPfbVrwk60ZyDrP/5nHlzllX4WSYlTVcGiHlxrLvomX2JnwOjZWzIMe
tCDMiJnrN9nARSg3rjGidLf7YFeMpNgk2ZrUTL2bI0BwnPelors4PBcy+yQhQn1W
ndRUcEpDT7opetf861SB7TH30mFH8EmKiNgj2pNmxG7FOvGQkUXjwlasw5jGQ+99
9jpgk4nvAgMBAAECggEABmEhdu6+h/wMzrdB1SkVUMFGbFQ5R7r/Y3F0w4FOq9ik
yRpntOEpdX1y5WP6LHAheuQ24zmj9F+13Vs/RbSqd4d2Xx14oJnFDOBQW7FMgrI8
XdzqGZ8d/P9YY3vOO0KqFq/u1iO6xEIMtxFrTzTt5HEWheo96EX1cWJ92Wi65e5d
sGxCUgg6/wKoefYdrbSNmNWKXr5Y/7ecT706tsBu0wLXb+zqV2WRO72TWLvD6EsW
eXO0SCI/BmI3bHGr5S1LGdCLcXZoE2d1DmNQSom2o99N1t4jCCHgCTzJ7+kB8WxV
LZy4oMEcT+556ZlTuOOXIImf3+RgYtMsLqiKMJA6xQKBgQDlxDquYeGHgCTmX79A
hX28JJfIGiJH3PTpvwEkkiuimlF1c9UMRlLxQZ3WmXh3q7RGNU8x2tKCr63Ch4tA
krL4olEwzOeYrduIsWInkBoerAj2eiNLOTtfP8SHLxjcSXeYJPv/D7oYJPhRgyE1
DaU/3dvFUqnmmsQ5pS0+jpXtTQKBgQDEwdvvG+YQS1SJ7ZrMLsOACmfHXva1ibnA
ero8MIHic+qdTwyLt2h7w1AxouFfFqCUCjrM56/Yj4WEHFAfwthfsC17E/eWt4Vm
F272sMOwCsQsZCO2QfC109SFukuQ8zIuPWPy0QF+qJlBa30gx40jCtjz6VjCo1sN
nQTL6DhmKwKBgHMtDo1jm34lClpBHMnnIMQzQ7KXByAm7s5NZPFEJIN5/+N0kRN6
HRG65rgwbmbut4uKJYzEOEoyblPZRkC0SOrB0xk3XdD3NdkrshxK7Az8B/Il/5Mx
uUVh3c42GawzV7P4timBZLO9tIyHwxmpIXEGcahUa76hTkPnPOri5tzxAoGARD/u
l2F5C1vmBjYaRQtPm0GAwCKLt2r/uOmZYjl9RFzrHAgIlQpYvt2AGseiH4bMyq1F
uj//ukIGkU306R+ASKjnDdNeRbSBHGmyfvXP22fQpolR7e2vnpLNHFoDzlLdrDZ1
Tgv71cCL8KplbBJsPaSMnwbpWBKsCevWdxilP6MCgYA3NeCEmN3WsUpv/RypnewJ
59oFV7xxoQxQwMAXLG8/K+SaPfa4ZZCWKsvMVfRlQcM+hKClEKKvtmP+90oCQDtK
NhkqV6GwaPekS5mKPe7qqtZK6gph+B4GlVNZuEztrfw0SKmL+CcAa78TeYf9CGTT
Rgypm7gJkl+MU7qSfPhC0Q==
-----END PRIVATE KEY-----


LOGIN_RSA_PUBLIC_KEY=-----BEGIN PUBLIC KEY-----
MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAsJg7QznYnGuRW1LVYzN3
vM5w9DrH7d0x14rO9VtV7TgiW7c1EapJ7IbF3LxRJKKevRaFeyoHPw7kz/Ko5Tsc
ute14naXf8y1TBwIAJyYds74K9LMGd3lhTMGhf7Hnen6oah4dzi0XG6dc41sCVM3
rGmj321a8JOtGcg6z/+Zx5c5ZV+FkmJU1XBoh5cay76Jl9iZ8Do2VsyDHrQgzIiZ
6zfZwEUoN64xonS3+2BXjKTYJNma1Ey9myNAcJz3paK7ODwXMvskIUJ9Vp3UVHBK
Q0+6KXrX/OtUge0x99JhR/BJiojYI9qTZsRuxTrxkJFF48JWrMOYxkPvffY6YJOJ
7wIDAQAB
-----END PUBLIC KEY-----

```

保存并退出（Ctrl+X, Y, Enter）。

### 2. 重启 Docker 容器

```bash
docker compose down
docker compose up -d --build
```

### 3. 验证部署

测试公钥接口：
```bash
curl http://124.222.103.154:81/api/v1/admin/login/public-key
```

预期响应：
```json
{
  "success": true,
  "public_key": "-----BEGIN PUBLIC KEY-----\nMIIBIjANBg..."
}
```

查看日志确认无错误：
```bash
docker compose logs -f
```

### 4. 前端测试

1. 访问：http://124.222.103.154:81
2. 打开 F12 开发者工具 → Network 面板
3. 执行登录操作
4. 应该看到：
   - `login/public-key` 请求成功
   - `login` POST 请求包含加密数据（encrypted_key, encrypted_data, iv）

## 常见问题

### Q: 仍然报错 "unexpected character"
**A:** 确保密钥是**真正的单行**，没有实际的换行符。检查 `.env` 文件中：
- `LOGIN_RSA_PRIVATE_KEY=` 后面应该是一整行
- 使用 `\n` 字符串表示换行，不是真正的换行

### Q: 如何验证密钥格式正确？
**A:** 运行以下命令检查：
```bash
grep "LOGIN_RSA" .env | wc -l
```
应该输出 `2`（两行配置）。

### Q: 解密失败怎么办？
**A:** 
1. 检查后端日志：`docker compose logs | grep "解密"`
2. 确认前后端使用的是同一对密钥
3. 重新生成密钥对并更新配置

## 安全提醒

⚠️ **重要：**
- 私钥 (`LOGIN_RSA_PRIVATE_KEY`) 必须保密
- 不要将 `.env` 文件提交到 Git
- 定期轮换密钥对
- 生产环境必须使用 HTTPS

## 完成！✅

现在登录加密功能应该可以正常工作了！
