"""
测试纯 AES 登录加密
"""
from crypto import CryptoHelper
import base64

# AES 密钥（Base64 编码）
aes_key_b64 = "w5M3AURDqCBlAHAr3zLnog=="

# 要加密的数据
login_data = {
    "username": "youzi",
    "password": "18880848565dhx"
}

print("=" * 60)
print("测试纯 AES 登录加密")
print("=" * 60)

# 加密
print("\n1. 加密数据...")
encrypted = CryptoHelper.aes_encrypt(login_data, aes_key_b64)
print(f"   encrypted_data: {encrypted['encrypted_data'][:50]}...")
print(f"   iv: {encrypted['iv']}")

# 解密
print("\n2. 解密数据...")
decrypted = CryptoHelper.aes_decrypt(
    encrypted_data=encrypted['encrypted_data'],
    key_b64=aes_key_b64,
    iv=encrypted['iv']
)
print(f"   username: {decrypted['username']}")
print(f"   password: {decrypted['password']}")

# 验证
if decrypted['username'] == login_data['username'] and decrypted['password'] == login_data['password']:
    print("\n✅ 加密解密成功！")
else:
    print("\n❌ 加密解密失败！")
