from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime
from zoneinfo import ZoneInfo
from enum import Enum

# 中国时区
CST = ZoneInfo("Asia/Shanghai")

def get_now():
    """获取当前中国时间（带时区）"""
    return datetime.now(CST)


def get_now_naive():
    """获取当前中国时间（naive，不带时区信息，用于存入数据库）"""
    return datetime.now(CST).replace(tzinfo=None)


class KamiType(str, Enum):
    day = "day"
    month = "month"
    lifetime = "lifetime"
    points = "points"
    times = "times"  # 次卡


class KamiStatus(str, Enum):
    unused = "unused"
    active = "active"
    frozen = "frozen"


class AdminUser(SQLModel, table=True):
    __tablename__ = "admin_users"

    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(unique=True, index=True, description="用户名")
    password_hash: str = Field(description="密码哈希")
    email: Optional[str] = Field(default=None, description="邮箱")
    phone: Optional[str] = Field(default=None, description="手机号")
    is_admin: bool = Field(default=False, description="是否为超级管理员")
    status: int = Field(default=1, description="状态：1启用，0禁用")
    created_at: datetime = Field(default_factory=get_now_naive, description="创建时间")
    last_login: Optional[datetime] = Field(default=None, description="最后登录时间")
    failed_attempts: int = Field(default=0, description="连续失败次数")
    locked_until: Optional[datetime] = Field(default=None, description="锁定到期时间")


class App(SQLModel, table=True):
    __tablename__ = "apps"

    id: Optional[int] = Field(default=None, primary_key=True)
    app_id: str = Field(max_length=64, unique=True, index=True, description="应用唯一标识")
    name: str = Field(description="应用名称")
    app_secret: str = Field(description="用于签名验证的密钥")
    rsa_public_key: str = Field(description="平台RSA公钥")
    rsa_private_key: str = Field(description="平台RSA私钥")
    status: int = Field(default=1, description="启停状态：1启用，0禁用")
    created_by: Optional[str] = Field(default=None, description="创建人用户名")
    created_at: datetime = Field(default_factory=get_now_naive, description="创建时间")

    # 关系
    kamis: List["Kami"] = Relationship(back_populates="app")
    devices: List["Device"] = Relationship(back_populates="app")


class Kami(SQLModel, table=True):
    __tablename__ = "kamis"

    id: Optional[int] = Field(default=None, primary_key=True)
    app_id: str = Field(max_length=64, foreign_key="apps.app_id", index=True, description="所属应用ID")
    kami_code: str = Field(unique=True, index=True, description="卡密代码")
    kami_type: KamiType = Field(description="卡密类型")
    status: KamiStatus = Field(default=KamiStatus.unused, description="卡密状态")
    bind_uuid: Optional[str] = Field(default=None, description="绑定的设备UUID")
    activate_time: Optional[datetime] = Field(default=None, description="激活时间")
    expire_time: Optional[datetime] = Field(default=None, description="到期时间")

    # 关系
    app: Optional[App] = Relationship(back_populates="kamis")
    event_logs: List["EventLog"] = Relationship(back_populates="kami")


class Device(SQLModel, table=True):
    __tablename__ = "devices"

    id: Optional[int] = Field(default=None, primary_key=True)
    app_id: str = Field(max_length=64, foreign_key="apps.app_id", index=True, description="所属应用ID")
    uuid: str = Field(index=True, description="设备UUID")
    fingerprint: str = Field(description="硬件特征码")
    last_ip: Optional[str] = Field(default=None, description="最后登录IP")
    risk_level: int = Field(default=0, description="风险等级：0正常，1警告，2黑名单")

    # 关系
    app: Optional[App] = Relationship(back_populates="devices")


class EventLog(SQLModel, table=True):
    __tablename__ = "event_logs"

    id: Optional[int] = Field(default=None, primary_key=True)
    app_id: Optional[str] = Field(default=None, max_length=64, index=True, description="所属应用ID（管理员登录为None）")
    kami_code: Optional[str] = Field(default=None, foreign_key="kamis.kami_code", index=True, description="关联卡密")
    event_type: str = Field(index=True, description="事件类型：login/activate/verify/heartbeat/admin_login")
    ip_address: Optional[str] = Field(default=None, description="IP地址")
    device_uuid: Optional[str] = Field(default=None, description="设备UUID")
    user_agent: Optional[str] = Field(default=None, description="User-Agent")
    payload: Optional[str] = Field(default=None, description="扩展业务数据(JSON字符串)")
    status: int = Field(default=1, description="状态：1成功，0失败")
    message: Optional[str] = Field(default=None, description="消息描述")
    created_at: datetime = Field(default_factory=get_now_naive, index=True, description="创建时间")

    # 关系
    kami: Optional[Kami] = Relationship(back_populates="event_logs")


class AppAuthorization(SQLModel, table=True):
    """应用授权表：记录谁被授权管理哪个应用"""
    __tablename__ = "app_authorizations"

    id: Optional[int] = Field(default=None, primary_key=True)
    app_id: str = Field(max_length=64, foreign_key="apps.app_id", index=True, description="应用ID")
    username: str = Field(index=True, description="被授权的用户名")
    granted_by: str = Field(description="授权人用户名")
    created_at: datetime = Field(default_factory=get_now_naive, description="授权时间")
