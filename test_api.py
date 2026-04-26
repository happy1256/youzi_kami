"""
快速测试 API 功能
"""

import requests
import json

BASE_URL = "http://localhost:8000"


def test_api():
    print("=" * 60)
    print("Youzi Kami API 功能测试")
    print("=" * 60)

    # 1. 健康检查
    print("\n1️⃣  测试健康检查...")
    r = requests.get(f"{BASE_URL}/health")
    print(f"   状态: {r.json()}")

    # 2. 管理员登录
    print("\n2️⃣  测试管理员登录...")
    r = requests.post(
        f"{BASE_URL}/api/v1/admin/login",
        params={"username": "admin", "password": "admin123"}
    )
    result = r.json()
    print(f"   登录结果: {result['success']}")
    token = result['token']
    print(f"   Token: {token[:50]}...")

    # 3. 创建应用
    print("\n3️⃣  测试创建应用...")
    r = requests.post(
        f"{BASE_URL}/api/v1/admin/apps",
        params={"name": "测试应用", "token": token}
    )
    result = r.json()
    print(f"   创建结果: {result['success']}")
    if result['success']:
        app_data = result['data']
        app_id = app_data['app_id']
        app_secret = app_data['app_secret']
        public_key = app_data['rsa_public_key']
        print(f"   App ID: {app_id}")
        print(f"   App Secret: {app_secret}")
        print(f"   RSA 公钥: {public_key[:50]}...")

        # 4. 批量生成卡密
        print("\n4️⃣  测试批量生成卡密...")
        r = requests.post(
            f"{BASE_URL}/api/v1/admin/kamis/batch",
            params={
                "app_id": app_id,
                "kami_type": "day",
                "count": 5,
                "token": token
            }
        )
        result = r.json()
        print(f"   生成结果: {result['success']}")
        if result['success']:
            codes = result['data']['codes']
            print(f"   生成的卡密数量: {len(codes)}")
            print(f"   卡密列表: {codes}")

            # 5. 获取卡密列表
            print("\n5️⃣  测试获取卡密列表...")
            r = requests.get(
                f"{BASE_URL}/api/v1/admin/kamis",
                params={
                    "app_id": app_id,
                    "page": 1,
                    "page_size": 10,
                    "token": token
                }
            )
            result = r.json()
            print(f"   查询结果: {result['success']}")
            if result['success']:
                print(f"   总数量: {result['data']['total']}")
                print(f"   当前页: {result['data']['page']}")

        # 6. 获取应用列表
        print("\n6️⃣  测试获取应用列表...")
        r = requests.get(
            f"{BASE_URL}/api/v1/admin/apps",
            params={"token": token}
        )
        result = r.json()
        print(f"   查询结果: {result['success']}")
        if result['success']:
            print(f"   应用数量: {len(result['data'])}")
            for app in result['data']:
                print(f"   - {app['name']} ({app['app_id']})")

    print("\n" + "=" * 60)
    print("✅ 所有测试完成！")
    print("=" * 60)
    print("\n📖 API 文档地址:")
    print(f"   Swagger UI: {BASE_URL}/docs")
    print(f"   ReDoc: {BASE_URL}/redoc")


if __name__ == "__main__":
    try:
        test_api()
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
