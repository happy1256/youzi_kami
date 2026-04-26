import redis
from config import settings

# 创建 Redis 连接池
redis_pool = redis.ConnectionPool.from_url(
    settings.REDIS_URL,
    decode_responses=True,
    max_connections=20
)

redis_client = redis.Redis(connection_pool=redis_pool)


def get_redis():
    """获取 Redis 客户端"""
    return redis_client
