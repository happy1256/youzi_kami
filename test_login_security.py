"""
测试登录风控功能
"""
import requests
import time
import json

BASE_URL = "http://localhost:8000/api/v1"

def test_login_security():
    print("=" * 60)
    print("登录风控功能测试")
    print("=" * 60)
    
    # 测试1: 正确密码登录
    print("\n【测试1】正确密码登录")
    r = requests.post(f"{BASE_URL}/admin/login", params={
        "username": "admin",
        "password": "admin123"
    })
    print(f"状态码: {r.status_code}")
    if r.status_code == 200:
        print("✅ 登录成功")
        data = r.json()
        print(f"Token: {data['token'][:50]}...")
        print(f"用户信息: {json.dumps(data.get('user_info', {}), ensure_ascii=False)}")
    else:
        print(f"❌ 失败: {r.text}")
    
    # 测试2: 错误密码（第1次）
    print("\n【测试2】错误密码 - 第1次")
    r = requests.post(f"{BASE_URL}/admin/login", params={
        "username": "admin",
        "password": "wrong_password"
    })
    print(f"状态码: {r.status_code}")
    print(f"响应: {r.json().get('detail', '')}")
    
    # 测试3: 错误密码（第2次）
    print("\n【测试3】错误密码 - 第2次")
    r = requests.post(f"{BASE_URL}/admin/login", params={
        "username": "admin",
        "password": "wrong_password"
    })
    print(f"状态码: {r.status_code}")
    print(f"响应: {r.json().get('detail', '')}")
    
    # 测试4: 错误密码（第3次 - 应该被锁定）
    print("\n【测试4】错误密码 - 第3次（应触发锁定）")
    r = requests.post(f"{BASE_URL}/admin/login", params={
        "username": "admin",
        "password": "wrong_password"
    })
    print(f"状态码: {r.status_code}")
    print(f"响应: {r.json().get('detail', '')}")
    
    if r.status_code == 423:
        print("✅ 账号已被锁定")
    
    # 测试5: 再次尝试登录（应该被拒绝）
    print("\n【测试5】锁定后再次尝试登录")
    r = requests.post(f"{BASE_URL}/admin/login", params={
        "username": "admin",
        "password": "admin123"
    })
    print(f"状态码: {r.status_code}")
    print(f"响应: {r.json().get('detail', '')}")
    
    if r.status_code == 423:
        print("✅ 锁定生效，无法登录")
    
    # 测试6: IP 限流测试
    print("\n【测试6】IP 限流测试（快速请求6次）")
    for i in range(6):
        r = requests.post(f"{BASE_URL}/admin/login", params={
            "username": "test_user",
            "password": "test_pass"
        })
        print(f"  请求 {i+1}: 状态码 {r.status_code}")
        if r.status_code == 429:
            print(f"  ✅ IP 限流生效: {r.json().get('detail', '')}")
            break
    
    print("\n" + "=" * 60)
    print("测试完成！")
    print("=" * 60)

if __name__ == "__main__":
    try:
        test_login_security()
    except Exception as e:
        print(f"\n❌ 测试出错: {e}")
        import traceback
        traceback.print_exc()
