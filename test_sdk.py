"""
SDK 使用示例和测试脚本
"""

from sdk import YouziClient, create_client
from crypto import RSACrypto


def test_sdk():
    """测试 SDK 功能"""

    # 1. 生成 RSA 密钥对（实际使用时从管理后台获取）
    print("=" * 60)
    print("步骤 1: 生成 RSA 密钥对")
    print("=" * 60)
    key_pair = RSACrypto.generate_key_pair()
    public_key = key_pair["public_key"]
    private_key = key_pair["private_key"]

    print(f"公钥:\n{public_key[:50]}...")
    print(f"私钥:\n{private_key[:50]}...")

    # 2. 创建客户端实例
    print("\n" + "=" * 60)
    print("步骤 2: 创建 YouziClient 实例")
    print("=" * 60)

    client = create_client(
        host="http://localhost:8000",
        app_id="test_app_123",
        app_secret="test_secret_456",
        public_key=public_key
    )

    print("✅ 客户端创建成功")

    # 3. 收集设备指纹
    print("\n" + "=" * 60)
    print("步骤 3: 收集设备指纹")
    print("=" * 60)
    fingerprint = client.get_device_fingerprint()
    print(f"设备指纹: {fingerprint}")

    # 4. 验证卡密（注意：需要先启动服务器并创建测试数据）
    print("\n" + "=" * 60)
    print("步骤 4: 验证卡密")
    print("=" * 60)

    try:
        result = client.verify_kami(
            kami="TESTKAMI123456",
            uuid="test-uuid-001",
            fingerprint=fingerprint
        )
        print(f"验证结果: {result}")
    except Exception as e:
        print(f"⚠️  验证失败（可能服务器未启动）: {e}")

    # 5. 上报行为事件
    print("\n" + "=" * 60)
    print("步骤 5: 上报行为事件")
    print("=" * 60)

    try:
        result = client.report_event(
            kami="TESTKAMI123456",
            event_type="login",
            extra_data={"level": 10, "score": 1000}
        )
        print(f"上报结果: {result}")
    except Exception as e:
        print(f"⚠️  上报失败（可能服务器未启动）: {e}")

    print("\n" + "=" * 60)
    print("测试完成！")
    print("=" * 60)


if __name__ == "__main__":
    test_sdk()
