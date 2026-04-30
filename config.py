from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用配置"""
    
    # 调试模式
    DEBUG: bool = False
    
    # 数据库配置
    DATABASE_URL: str = "mysql+pymysql://youzi_user:youzi_password_123@localhost:3306/youzi_kami"
    
    # Redis 配置
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # JWT 密钥
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # 安全配置
    TIMESTAMP_TOLERANCE: int = 60  # 时间戳容忍误差（秒）
    NONCE_TTL: int = 60  # nonce 缓存时间（秒）
    RATE_LIMIT_MAX: int = 100  # 每分钟最大请求次数
    RATE_LIMIT_WINDOW: int = 60  # 限流窗口（秒）
    
    # 登录加密配置（AES 密钥，Base64 编码）
    LOGIN_AES_KEY: Optional[str] = None  # AES 密钥（Base64 编码的 256-bit 密钥）
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"  # 忽略 .env 中未定义的额外变量


settings = Settings()
