from sqlmodel import create_engine, Session
from config import settings
import time
import sys
import logging

# 配置日志
logger = logging.getLogger(__name__)

def debug_print(msg: str):
    """只在调试模式下打印信息"""
    if settings.DEBUG:
        print(msg, flush=True)
        sys.stdout.flush()

# 创建数据库引擎
echo_sql = settings.DEBUG  # 只在调试模式下显示 SQL
engine = create_engine(
    settings.DATABASE_URL,
    echo=echo_sql,  # 根据 DEBUG 配置决定是否打印 SQL
    pool_pre_ping=True,  # 连接池健康检查
    pool_size=10,  # 连接池大小
    max_overflow=20  # 最大溢出连接数
)


def wait_for_db(max_retries=30, retry_interval=2):
    """
    等待数据库就绪
    
    Args:
        max_retries: 最大重试次数
        retry_interval: 重试间隔（秒）
    """
    import sys
    for attempt in range(1, max_retries + 1):
        try:
            with engine.connect() as conn:
                from sqlalchemy import text
                conn.execute(text("SELECT 1"))
            msg = f"✅ Database connection successful (attempt {attempt})"
            debug_print(msg)
            return True
        except Exception as e:
            msg = f"⚠️  Database connection failed (attempt {attempt}/{max_retries}): {e}"
            debug_print(msg)
            if attempt < max_retries:
                time.sleep(retry_interval)
            else:
                msg = "❌ Failed to connect to database after maximum retries"
                print(msg, flush=True)  # 关键错误，始终打印
                sys.stdout.flush()
                raise


def init_db():
    """初始化数据库表"""
    import sys
    from models import SQLModel, AdminUser
    from passlib.context import CryptContext
    from sqlalchemy import text
    
    # 等待数据库就绪
    wait_for_db()
    
    # 检查表是否已存在
    with engine.connect() as conn:
        result = conn.execute(text("SHOW TABLES"))
        existing_tables = [row[0] for row in result.fetchall()]
    
    # 如果表已存在，跳过创建（保留数据）
    required_tables = ['admin_users', 'apps', 'kamis', 'devices', 'event_logs', 'app_authorizations']
    tables_exist = all(table in existing_tables for table in required_tables)
    
    if tables_exist:
        msg = "ℹ️  Database tables already exist, skipping creation"
        debug_print(msg)
    else:
        # 只在表不存在时才创建
        msg = "🔨 Creating database tables..."
        print(msg, flush=True)  # 重要信息，始终打印
        sys.stdout.flush()
        
        with engine.connect() as conn:
            # 1. 创建 admin_users 表
            if 'admin_users' not in existing_tables:
                conn.execute(text("""
                    CREATE TABLE admin_users (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        username VARCHAR(255) NOT NULL UNIQUE,
                        password_hash VARCHAR(255) NOT NULL,
                        email VARCHAR(255),
                        phone VARCHAR(255),
                        is_admin BOOLEAN DEFAULT FALSE,
                        status INT DEFAULT 1,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                        last_login DATETIME,
                        failed_attempts INT DEFAULT 0,
                        locked_until DATETIME,
                        INDEX idx_username (username)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='管理员用户表'
                """))
                conn.commit()
                msg = "✅ Created admin_users table"
                debug_print(msg)
            
            # 2. 创建 apps 表（app_id 使用 VARCHAR(64)）
            if 'apps' not in existing_tables:
                conn.execute(text("""
                    CREATE TABLE apps (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        app_id VARCHAR(64) NOT NULL UNIQUE,
                        name VARCHAR(255) NOT NULL,
                        app_secret VARCHAR(255) NOT NULL,
                        rsa_public_key TEXT NOT NULL,
                        rsa_private_key TEXT NOT NULL,
                        status INT DEFAULT 1,
                        created_by VARCHAR(255),
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                        INDEX idx_app_id (app_id)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='应用表'
                """))
                conn.commit()
                msg = "✅ Created apps table"
                debug_print(msg)
            
            # 3. 创建 kamis 表
            if 'kamis' not in existing_tables:
                conn.execute(text("""
                    CREATE TABLE kamis (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        app_id VARCHAR(64) NOT NULL,
                        kami_code VARCHAR(255) NOT NULL UNIQUE,
                        kami_type ENUM('day', 'month', 'lifetime', 'points', 'times') NOT NULL,
                        status ENUM('unused', 'active', 'frozen') DEFAULT 'unused',
                        bind_uuid VARCHAR(255),
                        activate_time DATETIME,
                        expire_time DATETIME,
                        INDEX idx_app_id (app_id),
                        INDEX idx_kami_code (kami_code),
                        FOREIGN KEY (app_id) REFERENCES apps(app_id) ON DELETE CASCADE
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='卡密表'
                """))
                conn.commit()
                msg = "✅ Created kamis table"
                debug_print(msg)
            
            # 4. 创建 devices 表
            if 'devices' not in existing_tables:
                conn.execute(text("""
                    CREATE TABLE devices (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        app_id VARCHAR(64) NOT NULL,
                        uuid VARCHAR(255) NOT NULL,
                        fingerprint TEXT NOT NULL,
                        last_ip VARCHAR(255),
                        risk_level INT DEFAULT 0,
                        INDEX idx_app_id (app_id),
                        INDEX idx_uuid (uuid),
                        FOREIGN KEY (app_id) REFERENCES apps(app_id) ON DELETE CASCADE
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备表'
                """))
                conn.commit()
                msg = "✅ Created devices table"
                debug_print(msg)
            
            # 5. 创建 event_logs 表
            if 'event_logs' not in existing_tables:
                conn.execute(text("""
                    CREATE TABLE event_logs (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        app_id VARCHAR(64),
                        kami_code VARCHAR(255),
                        event_type VARCHAR(255) NOT NULL,
                        ip_address VARCHAR(255),
                        device_uuid VARCHAR(255),
                        user_agent TEXT,
                        payload TEXT,
                        status INT DEFAULT 1,
                        message TEXT,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                        INDEX idx_app_id (app_id),
                        INDEX idx_kami_code (kami_code),
                        INDEX idx_event_type (event_type),
                        INDEX idx_created_at (created_at),
                        FOREIGN KEY (kami_code) REFERENCES kamis(kami_code) ON DELETE SET NULL
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='事件日志表'
                """))
                conn.commit()
                msg = "✅ Created event_logs table"
                debug_print(msg)
            
            # 6. 创建 app_authorizations 表（app_id 同样使用 VARCHAR(64)）
            if 'app_authorizations' not in existing_tables:
                conn.execute(text("""
                    CREATE TABLE app_authorizations (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        app_id VARCHAR(64) NOT NULL,
                        username VARCHAR(255) NOT NULL,
                        granted_by VARCHAR(255) NOT NULL,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                        INDEX idx_username (username),
                        INDEX idx_app_id (app_id),
                        FOREIGN KEY (app_id) REFERENCES apps(app_id) ON DELETE CASCADE
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='应用授权表'
                """))
                conn.commit()
                msg = "✅ Created app_authorizations table"
                debug_print(msg)
        
        msg = "✅ All database tables created successfully"
        debug_print(msg)
    
    # 初始化默认 admin 用户
    _init_default_admin()


def get_session():
    """获取数据库会话"""
    with Session(engine) as session:
        yield session


def _init_default_admin():
    """初始化默认 admin 用户（如果不存在）"""
    from models import AdminUser
    from sqlmodel import select
    import hashlib
    import os
    
    def hash_password(password: str) -> str:
        """密码哈希（使用 SHA256 + salt）"""
        salt = os.urandom(32).hex()
        password_hash = hashlib.sha256((password + salt).encode('utf-8')).hexdigest()
        return f"{salt}${password_hash}"
    
    with Session(engine) as session:
        # 检查是否已有 admin 用户
        statement = select(AdminUser).where(AdminUser.username == "admin")
        existing_admin = session.exec(statement).first()
        
        if not existing_admin:
            # 创建默认 admin 用户
            default_admin = AdminUser(
                username="admin",
                password_hash=hash_password("admin123"),  # 使用 SHA256 + salt
                is_admin=True,
                status=1
            )
            session.add(default_admin)
            session.commit()
            msg = "✅ Default admin user created (username: admin, password: admin123)"
            debug_print(msg)
        else:
            msg = "ℹ️  Admin user already exists"
            debug_print(msg)
