"""
测试解密登录数据
"""
from crypto import CryptoHelper

# 从 .env 文件读取密钥（手动复制）
private_key = """-----BEGIN PRIVATE KEY-----
MIIEuwIBADANBgkqhkiG9w0BAQEFAASCBKUwggShAgEAAoIBAQCoi/dMq/xAn3Az
8E4q49ZNkjohow0I3BreAg2LTyMcv7WJBjxSTl/BW+7P/JQt6kTvGVzzxqVdpsn/
xNZbJJvtfT+8uHfA0rrmGfAonGqVSZcWRoVV465a9koUAPht5k0Fkr2EFOJ1Jp1XE
aUfR5FqxR5BmevN6ztGKCiEwNKgLKA7kwEzgWpJf/lwi46h67TIM4XyhzyheekIn
VC6VXgIx/u4qT5etJDJ7CqWDuCj8wDuCBznOmJrkt0bVJjzg5LEovpq54hyjKd8V
EDVXPmvDdNPbzigeOWMAA8fOq6yzC3JUVO+3USgEW/0uQKJOjR+E+a2bxYW45KtX
m/iYcOnJAgMBAAECgf9NT0EAKtroyWgB8cLbRxSK5hWKLDkn0xLB3gBmLuJY5kEo
y9BTCToqYlTDrunl6Rzb+qPd7iXeIFdVzNbd8hIHT1Hd3OA/6KpyqSWWb1w++kZA
uUKdtyqrbvkRQFLpDI28j0nqbGF3BZMx9pRyl+of6EE/RJnYDAsRCwKI9NgEGT4u
77EKEeULs6I7NmPOr7QYgiv9VM0br93oxzWU1dA/r7n2sjAdU2PBUkWr98P7jG+h
jP1UxEPdTVP5B+CumMxOSnr1CnFOucyR5lmIPZNPTWG3oLfBr2qDrZ1Tleeg9de1
f8TgMrNKVBL7qf1VJyl19jcBe4yXF7U+Ivy9+rMCgYEA0g+F9dQo/f1OSHaip31/
u2tFSLjZWD4AhyFeZgscPvmrnplUT4g6Tm+Y+4Aj33ta1w2ZjBEq0RREYxxcD+Hx
AT4Y5V6mmFtz4FzJdjqj3BgJsdar0qKufaunDCki7Mu+k8R4lQCTdUFHRQYRF12o
Vq+0q9Q5JZDyHfQhU4XoQ08CgYEAzWg90AbvatQRCnotS2Aj8tWEjWeWhQh5GvMc
61plfrP7pPSRmi7DwMCCGJsIEF4lUJUutTq7LA5FjgQTyzA/Zt88dlqTtqvpH9H1
D8umFTQhUWyfSAtfUMZy7tWEhJ6zcb/dHgN69OTqYp4JoEfYpz0VPFaecmY9mM/x
1smzm2cCgYA6ffoWZtp3RzaqNOa77tVHkeo8AsT6rmElP6Ryk7tsyccBJb71WoCp
4KdfuOHEVCwKYA4Wk50xlQwp8PatsYOTjgAOtpl7KVQN8KhklJWWLtdcPuOfho9C
DS850qaX+2/446eUDhIBf4jh7nuJ3xmF8e1EP5ceH8tbjeRNxqbTPwKBgQCm4aMe
qRPI6kRyC7NTAugR+ZE4xUlQCgNCdvQu7oF5QEcZzK2i442cw4qu7P3PNn4Ai0Oo
b+/zqiCucfeW5DsOnB3mVk6eYesENDNywtTLc1ACdEqwYLTuzlxAWG7SxJErwGKo
aNFzt6wJtTZC5zxJG2JuZD1U2mX/CisEg1kNzwKBgHqeaabS+czzaL+2XysLxVX6
TBik+KAOUP4n99QZLnRCN10JIbLole11Ga/5DQthcbcBVhH8ul9WlHxgoBzO5WnPRJ
OicrSYFFx2V+qm4kU8qKsiXS+5Cn/mU210Fx6k3T7ohSzQDOxG3V+1jbe3z+U93B
nmDAa+IjEHRP22/o+R3c
-----END PRIVATE KEY-----
"""

# 前端发送的加密数据
encrypted_key = "A9QCaSG/58y3taVdll9MhaShic/k7gMZECnkpOx1PP3b8CKu1W8EPTVQx7l0vrCu3wD7JK5xX0GY9cQmLexnk8YLo4d0+vIt0xnOg3VALtr2gOCI2epk4XUHfXyexOD2Tlr2vDyikFp698fWOOmx4VOGzoL0LnPAZwV+CcsO9c7+StIlpLBb2yfTCpb8Nu+Z73WsPcpiZYvsL1dx4rJ1DzvtXBYq5W3umDagxiLdpyXpPN54EZnsJOvNgedS5I3yfYoUkvMDdRGkb/HRVungmm3mXT43HGPKdKeJVRh+IRYxeQGlXQnsB2Fordsj+ZoqI1D2FDYrdKU/EKO6XCWQDQ=="
encrypted_data = "qdlXOJ8DI5J+a3vktnGCDna3HIAfiMGk2KcsS61VWfut9mnYq3yRZ4wR8HnMpZtJhVhONStp3ns14ExUHFdy+Q=="
iv = "xKVy9cA/X3/GYUTFPIK3Zg=="

try:
    # 解密
    decrypted = CryptoHelper.decrypt_payload(
        encrypted_key_b64=encrypted_key,
        encrypted_data=encrypted_data,
        iv=iv,
        private_key_pem=private_key
    )
    
    print("✅ 解密成功！")
    print(f"用户名: {decrypted.get('username')}")
    print(f"密码: {decrypted.get('password')}")
except Exception as e:
    print(f"❌ 解密失败: {e}")
    import traceback
    traceback.print_exc()
