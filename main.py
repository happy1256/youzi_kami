"""
Youzi Kami - FastAPI 主应用入口
"""

import logging
import os
from datetime import datetime
from logging.handlers import RotatingFileHandler
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import init_db
from routes_sdk import router as sdk_router
from routes_admin import router as admin_router
from config import settings

# 创建 logs 目录
log_dir = "logs"
if not os.path.exists(log_dir):
    os.makedirs(log_dir)

# 生成日志文件名（带日期）
log_file = os.path.join(log_dir, f"youzi_kami_{datetime.now().strftime('%Y%m%d')}.log")

# 配置日志格式
log_format = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# 根据 DEBUG 配置设置日志级别
if settings.DEBUG:
    log_level = logging.DEBUG
else:
    log_level = logging.INFO

# 配置根日志记录器
logger = logging.getLogger()
logger.setLevel(log_level)

# 清除已有的处理器
logger.handlers.clear()

# 控制台处理器
console_handler = logging.StreamHandler()
console_handler.setLevel(log_level)
console_handler.setFormatter(log_format)
logger.addHandler(console_handler)

# 文件处理器（自动轮转，最大 10MB，保留 5 个备份）
file_handler = RotatingFileHandler(
    log_file,
    maxBytes=10*1024*1024,  # 10MB
    backupCount=5,
    encoding='utf-8'
)
file_handler.setLevel(log_level)
file_handler.setFormatter(log_format)
logger.addHandler(file_handler)

# 获取应用日志记录器
app_logger = logging.getLogger("youzi_kami")

# 创建 FastAPI 应用
app = FastAPI(
    title="Youzi Kami API",
    description="柚子卡密系统 - 多租户卡密分发与验证平台",
    version="1.0.0",
    debug=settings.DEBUG  # 控制是否显示调试信息
)

# 配置 CORS（跨域资源共享）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(sdk_router)
app.include_router(admin_router)


@app.on_event("startup")
async def startup_event():
    """应用启动时初始化数据库"""
    init_db()
    app_logger.info("✅ Database initialized successfully")
    app_logger.info(f"Application started in {'DEBUG' if settings.DEBUG else 'PRODUCTION'} mode")
    app_logger.info(f"Log file: {log_file}")


@app.get("/", tags=["Root"])
async def root():
    """根路径"""
    return {
        "message": "Welcome to Youzi Kami API",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """健康检查接口"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
