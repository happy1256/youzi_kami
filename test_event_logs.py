"""
测试日志记录功能
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

def test_event_logs():
    print("=" * 80)
    print("测试事件日志记录功能")
    print("=" * 80)
    
    # 1. 登录获取 Token
    print("\n【步骤1】管理员登录")
    r = requests.post(f"{BASE_URL}/admin/login", params={
        "username": "admin",
        "password": "admin123"
    })
    
    if r.status_code != 200:
        print(f"❌ 登录失败: {r.text}")
        return
    
    token = r.json()["token"]
    print("✅ 登录成功")
    
    # 2. 查看管理员登录日志
    print("\n【步骤2】查看管理员登录日志（Redis）")
    r = requests.get(f"{BASE_URL}/admin/login-logs", params={"token": token, "limit": 5})
    if r.status_code == 200:
        logs = r.json()["data"]
        print(f"✅ 找到 {len(logs)} 条登录日志")
        for log in logs[:3]:
            print(f"  - {log['timestamp']}: {log['username']} - {log['message']}")
    
    # 3. 查看事件日志
    print("\n【步骤3】查看所有事件日志（数据库）")
    r = requests.get(f"{BASE_URL}/admin/event-logs", params={
        "token": token,
        "page": 1,
        "page_size": 10
    })
    
    if r.status_code == 200:
        data = r.json()
        print(f"✅ 总共 {data['total']} 条日志，当前页 {data['page']}/{data['total_pages']}")
        
        if data['data']:
            print("\n最近的事件日志：")
            for log in data['data'][:5]:
                status_icon = "✅" if log['status'] == 1 else "❌"
                print(f"  {status_icon} [{log['created_at']}] {log['event_type']}")
                print(f"     消息: {log['message']}")
                if log['ip_address']:
                    print(f"     IP: {log['ip_address']}")
                print()
        else:
            print("  （暂无日志记录）")
    
    # 4. 按类型过滤日志
    print("\n【步骤4】查看管理员登录事件日志")
    r = requests.get(f"{BASE_URL}/admin/event-logs", params={
        "token": token,
        "event_type": "admin_login",
        "page": 1,
        "page_size": 5
    })
    
    if r.status_code == 200:
        data = r.json()
        print(f"✅ 找到 {data['total']} 条管理员登录日志")
        for log in data['data'][:3]:
            status_icon = "✅" if log['status'] == 1 else "❌"
            print(f"  {status_icon} {log['message']}")
    
    print("\n" + "=" * 80)
    print("测试完成！")
    print("=" * 80)
    print("\n💡 提示：")
    print("  - 卡密激活/验证时会自动记录日志到 event_logs 表")
    print("  - 管理员登录会同时记录到 Redis 和 MySQL")
    print("  - 日志保留30天，每天凌晨2点自动清理")
    print("  - 运行 task_clean_logs.py 启动定时清理任务")


if __name__ == "__main__":
    try:
        test_event_logs()
    except Exception as e:
        print(f"\n❌ 测试出错: {e}")
        import traceback
        traceback.print_exc()
