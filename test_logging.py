"""
测试日志记录功能
"""
import sys
sys.path.insert(0, '.')

from datetime import datetime
from sqlmodel import Session, select
from database import engine
from models import EventLog, App, get_now
from routes_admin import log_admin_action


def test_log_creation():
    """测试日志创建功能"""
    print("🧪 测试日志创建功能...")
    
    with Session(engine) as session:
        # 创建一个测试应用
        test_app = App(
            app_id="test_app_001",
            name="测试应用",
            app_secret="test_secret",
            rsa_public_key="test_public_key",
            rsa_private_key="test_private_key",
            status=1,
            created_by="test_user",
            created_at=get_now()
        )
        
        # 检查应用是否已存在
        existing_app = session.exec(select(App).where(App.app_id == "test_app_001")).first()
        if not existing_app:
            session.add(test_app)
            session.commit()
            print("✅ 测试应用创建成功")
        else:
            print("ℹ️ 测试应用已存在")
        
        # 测试记录日志
        log_admin_action(
            session=session,
            username="test_user",
            event_type="test_event",
            app_id="test_app_001",
            payload={"test": "data"},
            message="测试日志记录"
        )
        
        # 查询刚创建的日志
        logs = session.exec(
            select(EventLog)
            .where(EventLog.app_id == "test_app_001")
            .where(EventLog.event_type == "test_event")
            .order_by(EventLog.created_at.desc())
        ).all()
        
        if logs:
            latest_log = logs[0]
            print(f"✅ 日志记录成功:")
            print(f"   - ID: {latest_log.id}")
            print(f"   - 事件类型: {latest_log.event_type}")
            print(f"   - 消息: {latest_log.message}")
            print(f"   - 创建时间: {latest_log.created_at}")
            print(f"   - 创建时间(ISO): {latest_log.created_at.isoformat()}")
            
            # 检查时间是否为北京时间
            now_beijing = get_now()
            time_diff = abs((now_beijing - latest_log.created_at).total_seconds())
            if time_diff < 60:  # 1分钟内的差异认为是正常的
                print("✅ 时间戳正确（北京时间）")
            else:
                print(f"⚠️ 时间戳可能有误，与北京时间相差 {time_diff} 秒")
        else:
            print("❌ 未找到日志记录")
        
        # 清理测试数据
        session.delete(test_app)
        for log in logs:
            session.delete(log)
        session.commit()
        print("🧹 测试数据已清理")


if __name__ == "__main__":
    test_log_creation()
