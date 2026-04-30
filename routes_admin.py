"""
Admin 管理后台接口路由
包含应用管理、卡密管理、日志查询等接口
需要 JWT 认证
"""

import uuid
import string
import random
import json
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

# 中国时区
CST = ZoneInfo("Asia/Shanghai")

def get_now():
    """获取当前中国时间"""
    return datetime.now(CST)
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlmodel import Session, select
from database import get_session
from redis_client import get_redis
from models import App, Kami, EventLog, Device, AdminUser, KamiType, KamiStatus, AppAuthorization
from datetime_utils import to_api_beijing_iso
from crypto import RSACrypto
from config import settings
from jose import jwt, JWTError
import hashlib
import os


def hash_password(password: str) -> str:
    """密码哈希（使用 SHA256 + salt）"""
    salt = os.urandom(32).hex()
    password_hash = hashlib.sha256((password + salt).encode('utf-8')).hexdigest()
    return f"{salt}${password_hash}"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    try:
        salt, stored_hash = hashed_password.split('$')
        password_hash = hashlib.sha256((plain_password + salt).encode('utf-8')).hexdigest()
        return password_hash == stored_hash
    except:
        return False


def _cleanup_used_times_kamis(session: Session, app_id: str):
    """
    自动清理过期或已使用的次卡
    - 过期的次卡（expire_time < now 且 status == active）
    - 已使用完的次卡（这里简化处理，假设次卡使用后状态变为 unused 以外的状态）
    """
    # get_now() 返回带时区的时间，需要去掉时区信息后与数据库中的 naive datetime 比较
    now = get_now().replace(tzinfo=None)
    
    # 查找过期的次卡
    expired_kamis = session.exec(
        select(Kami).where(
            Kami.app_id == app_id,
            Kami.kami_type == KamiType.times,
            Kami.status == KamiStatus.active,
            Kami.expire_time < now
        )
    ).all()
    
    # 删除过期的次卡
    for kami in expired_kamis:
        session.delete(kami)
    
    # 查找已使用过的次卡（status != unused 且有 bind_uuid）
    used_kamis = session.exec(
        select(Kami).where(
            Kami.app_id == app_id,
            Kami.kami_type == KamiType.times,
            Kami.status != KamiStatus.unused,
            Kami.bind_uuid != None
        )
    ).all()
    
    # 删除已使用的次卡
    for kami in used_kamis:
        session.delete(kami)
    
    # 提交删除操作
    if expired_kamis or used_kamis:
        session.commit()


def check_app_permission(session: Session, app_id: str, username: str, is_admin: bool) -> bool:
    """
    检查用户是否有权限操作应用
    - admin 用户有所有权限
    - 应用创建者有权限
    - 被授权的用户有权限
    """
    if is_admin:
        return True
    
    # 检查是否是创建者
    statement = select(App).where(App.app_id == app_id)
    app = session.exec(statement).first()
    if app and app.created_by == username:
        return True
    
    # 检查是否被授权
    auth_statement = select(AppAuthorization).where(
        AppAuthorization.app_id == app_id,
        AppAuthorization.username == username
    )
    authorization = session.exec(auth_statement).first()
    if authorization:
        return True
    
    return False


def log_admin_action(session: Session, username: str, event_type: str, app_id: Optional[str] = None, 
                     payload: Optional[dict] = None, status: int = 1, message: Optional[str] = None):
    """
    记录管理员操作日志
    
    Args:
        session: 数据库会话
        username: 操作用户名
        event_type: 事件类型
        app_id: 应用ID（可选）
        payload: 额外数据（字典）
        status: 状态（1成功，0失败）
        message: 消息描述
    """
    import json
    
    log = EventLog(
        app_id=app_id,
        event_type=event_type,
        payload=json.dumps(payload) if payload else None,
        status=status,
        message=message or f"用户 {username} 执行了 {event_type} 操作",
        # get_now() 返回带时区的时间，需要去掉时区信息后存入数据库
        created_at=get_now().replace(tzinfo=None)
    )
    session.add(log)
    session.commit()

router = APIRouter(prefix="/api/v1/admin", tags=["Admin"])


# ==================== JWT 工具函数 ====================

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """创建 JWT Token"""
    to_encode = data.copy()
    if expires_delta:
        expire = get_now() + expires_delta
    else:
        expire = get_now() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> dict:
    """验证 JWT Token"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")


async def get_current_user(token: str = Query(..., description="JWT Token")):
    """获取当前用户（依赖注入）"""
    return verify_token(token)


# ==================== 应用管理接口 ====================

@router.post("/apps", summary="创建应用")
async def create_app(
    name: str,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """创建新应用，自动生成 app_id、app_secret 和 RSA 密钥对"""
    # 生成唯一标识
    app_id = f"app_{uuid.uuid4().hex[:12]}"
    app_secret = uuid.uuid4().hex

    # 生成 RSA 密钥对
    key_pair = RSACrypto.generate_key_pair()

    app = App(
        app_id=app_id,
        name=name,
        app_secret=app_secret,
        rsa_public_key=key_pair["public_key"],
        rsa_private_key=key_pair["private_key"],
        status=1,
        created_by=current_user.get("sub"),  # 记录创建人
        created_at=get_now().replace(tzinfo=None)  # 记录创建时间（naive datetime）
    )

    session.add(app)
    session.commit()
    session.refresh(app)

    # 记录日志
    username = current_user.get("sub")
    log_admin_action(
        session=session,
        username=username,
        event_type="app_create",
        app_id=app.app_id,
        payload={"app_name": name},
        message=f"用户 {username} 创建了应用 {name}"
    )

    return {
        "success": True,
        "message": "应用创建成功",
        "data": {
            "app_id": app.app_id,
            "name": app.name,
            "app_secret": app.app_secret,
            "rsa_public_key": app.rsa_public_key,
            "created_by": app.created_by,
            "created_at": to_api_beijing_iso(app.created_at, naive="civil") if app.created_at else None,
            "status": app.status
        }
    }


@router.get("/apps", summary="获取应用列表")
async def list_apps(
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """获取应用列表（所有人可见）"""
    statement = select(App)
    apps = session.exec(statement).all()

    return {
        "success": True,
        "data": [
            {
                "id": app.id,
                "app_id": app.app_id,
                "name": app.name,
                "app_secret": app.app_secret,
                "created_by": app.created_by,
                "created_at": to_api_beijing_iso(app.created_at, naive="civil") if app.created_at else None,
                "status": app.status,
                # 查询该应用的授权用户列表
                "authorized_users": [
                    auth.username 
                    for auth in session.exec(
                        select(AppAuthorization).where(AppAuthorization.app_id == app.app_id)
                    ).all()
                ]
            }
            for app in apps
        ]
    }


@router.put("/apps/{app_id}", summary="更新应用状态")
async def update_app_status(
    app_id: str,
    status: int,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """启用或禁用应用（非 admin 只能操作自己的应用）"""
    statement = select(App).where(App.app_id == app_id)
    app = session.exec(statement).first()

    if not app:
        raise HTTPException(status_code=404, detail="App not found")
    
    # 权限检查：非 admin 只能操作自己有权限的应用
    username = current_user.get("sub")
    is_admin = current_user.get("is_admin", False)
    if not check_app_permission(session, app_id, username, is_admin):
        raise HTTPException(status_code=403, detail="无权操作此应用")

    app.status = status
    session.add(app)
    session.commit()

    return {"success": True, "message": "应用状态已更新"}


@router.delete("/apps/{app_id}", summary="删除应用")
async def delete_app(
    app_id: str,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """删除应用（会级联删除关联的卡密、设备和日志，非 admin 只能删除自己的应用）"""
    statement = select(App).where(App.app_id == app_id)
    app = session.exec(statement).first()

    if not app:
        raise HTTPException(status_code=404, detail="应用不存在")
    
    # 权限检查：只有创建者或 admin 可以删除应用
    username = current_user.get("sub")
    is_admin = current_user.get("is_admin", False)
    if not is_admin and app.created_by != username:
        raise HTTPException(status_code=403, detail="无权删除此应用，只有创建者可以删除")

    # 统计关联数据
    kami_count = len(session.exec(select(Kami).where(Kami.app_id == app_id)).all())
    device_count = len(session.exec(select(Device).where(Device.app_id == app_id)).all())
    auth_count = len(session.exec(select(AppAuthorization).where(AppAuthorization.app_id == app_id)).all())
    
    # 先删除关联的授权记录
    auths = session.exec(select(AppAuthorization).where(AppAuthorization.app_id == app_id)).all()
    for auth in auths:
        session.delete(auth)
    
    # 先删除关联的卡密（避免外键约束问题）
    kamis = session.exec(select(Kami).where(Kami.app_id == app_id)).all()
    for kami in kamis:
        session.delete(kami)
    
    # 先删除关联的设备
    devices = session.exec(select(Device).where(Device.app_id == app_id)).all()
    for device in devices:
        session.delete(device)
    
    # 最后删除应用
    session.delete(app)
    session.commit()
    
    # 记录日志
    username = current_user.get("sub")
    log_admin_action(
        session=session,
        username=username,
        event_type="app_delete",
        app_id=app_id,
        payload={"kami_count": kami_count, "device_count": device_count, "auth_count": auth_count},
        message=f"用户 {username} 删除了应用 {app.name}"
    )

    return {
        "success": True,
        "message": f"应用已删除，同时删除了 {kami_count} 个卡密、{device_count} 个设备记录和 {auth_count} 条授权记录"
    }


# ==================== 卡密管理接口 ====================

def generate_kami_code(length: int = 16) -> str:
    """生成随机卡密代码"""
    characters = string.ascii_uppercase + string.digits
    return ''.join(random.choices(characters, k=length))


def getTypeText(kami_type: str) -> str:
    """获取卡密类型文本"""
    type_map = {
        'day': '天卡',
        'month': '月卡',
        'lifetime': '永久卡',
        'points': '积分卡',
        'times': '次卡'
    }
    return type_map.get(kami_type, kami_type)


@router.post("/kamis/batch", summary="批量生成卡密")
async def batch_create_kamis(
    app_id: str,
    kami_type: str,
    count: int = Query(ge=1, le=1000, description="生成数量"),
    times: Optional[int] = Query(None, description="次卡次数（仅次卡类型需要）"),
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """批量生成卡密"""
    # 验证应用是否存在
    statement = select(App).where(App.app_id == app_id)
    app = session.exec(statement).first()

    if not app:
        raise HTTPException(status_code=404, detail="App not found")
    
    # 权限检查：非 admin 只能在自己有权限的应用下生成卡密
    username = current_user.get("sub")
    is_admin = current_user.get("is_admin", False)
    if not check_app_permission(session, app_id, username, is_admin):
        raise HTTPException(status_code=403, detail="无权在此应用下生成卡密")

    # 验证卡密类型
    try:
        kami_type_enum = KamiType(kami_type)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid kami_type")
    
    # 次卡类型需要指定次数
    if kami_type_enum == KamiType.times:
        if not times or times <= 0:
            raise HTTPException(status_code=400, detail="次卡类型必须指有效的次数")

    # 批量生成卡密
    kamis = []
    generated_codes = []

    for _ in range(count):
        kami_code = generate_kami_code()

        # 确保唯一性
        while True:
            check_stmt = select(Kami).where(Kami.kami_code == kami_code)
            existing = session.exec(check_stmt).first()
            if not existing:
                break
            kami_code = generate_kami_code()

        kami = Kami(
            app_id=app_id,
            kami_code=kami_code,
            kami_type=kami_type_enum,
            status=KamiStatus.unused
        )
        
        # 如果是次卡，将次数存储在 payload 中（需要扩展模型或另建表）
        # 这里简化处理，暂时不存储次数，实际项目中可以添加 times_left 字段
        
        kamis.append(kami)
        generated_codes.append(kami_code)

    session.add_all(kamis)
    session.commit()
    
    # 记录日志
    username = current_user.get("sub")
    log_admin_action(
        session=session,
        username=username,
        event_type="kami_generate",
        app_id=app_id,
        payload={"count": count, "kami_type": kami_type, "times": times if kami_type_enum == KamiType.times else None},
        message=f"用户 {username} 生成了 {count} 个{getTypeText(kami_type)}卡密"
    )

    return {
        "success": True,
        "message": f"成功生成 {count} 个卡密",
        "data": {
            "count": count,
            "kami_type": kami_type,
            "times": times if kami_type_enum == KamiType.times else None,
            "codes": generated_codes
        }
    }


@router.get("/kamis", summary="获取卡密列表")
async def list_kamis(
    app_id: str,
    status: Optional[str] = Query(None, description="卡密状态过滤"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """获取卡密列表（支持分页和过滤）"""
    # 验证应用是否存在
    statement_app = select(App).where(App.app_id == app_id)
    app = session.exec(statement_app).first()
    
    if not app:
        raise HTTPException(status_code=404, detail="App not found")
    
    # 权限检查：非 admin 只能查看自己有权限的应用的卡密
    username = current_user.get("sub")
    is_admin = current_user.get("is_admin", False)
    if not check_app_permission(session, app_id, username, is_admin):
        raise HTTPException(status_code=403, detail="无权查看此应用的卡密")
    
    # 自动清理过期或已使用的次卡
    _cleanup_used_times_kamis(session, app_id)

    statement = select(Kami).where(Kami.app_id == app_id)

    if status:
        try:
            status_enum = KamiStatus(status)
            statement = statement.where(Kami.status == status_enum)
        except ValueError:
            pass

    # 分页
    offset = (page - 1) * page_size
    statement = statement.offset(offset).limit(page_size)

    kamis = session.exec(statement).all()

    # 统计总数
    count_stmt = select(Kami).where(Kami.app_id == app_id)
    if status:
        try:
            status_enum = KamiStatus(status)
            count_stmt = count_stmt.where(Kami.status == status_enum)
        except ValueError:
            pass
    total = len(session.exec(count_stmt).all())

    return {
        "success": True,
        "data": {
            "total": total,
            "page": page,
            "page_size": page_size,
            "items": [
                {
                    "id": kami.id,
                    "kami_code": kami.kami_code,
                    "kami_type": kami.kami_type.value,
                    "status": kami.status.value,
                    "bind_uuid": kami.bind_uuid,
                    "activate_time": to_api_beijing_iso(kami.activate_time, naive="civil"),
                    "expire_time": to_api_beijing_iso(kami.expire_time, naive="civil")
                }
                for kami in kamis
            ]
        }
    }


@router.put("/kamis/{kami_code}/freeze", summary="冻结卡密")
async def freeze_kami(
    kami_code: str,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """冻结指定卡密"""
    statement = select(Kami).where(Kami.kami_code == kami_code)
    kami = session.exec(statement).first()

    if not kami:
        raise HTTPException(status_code=404, detail="Kami not found")

    kami.status = KamiStatus.frozen
    session.add(kami)
    session.commit()

    return {"success": True, "message": "卡密已冻结"}


# ==================== 应用授权管理接口 ====================

@router.post("/apps/{app_id}/authorize", summary="授权用户管理应用")
async def authorize_user(
    app_id: str,
    username: str,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    创建者授权其他用户管理应用
    只有应用创建者或 admin 可以授权
    """
    # 验证应用是否存在
    statement = select(App).where(App.app_id == app_id)
    app = session.exec(statement).first()
    
    if not app:
        raise HTTPException(status_code=404, detail="应用不存在")
    
    # 权限检查：只有创建者或 admin 可以授权
    current_username = current_user.get("sub")
    is_admin = current_user.get("is_admin", False)
    if not is_admin and app.created_by != current_username:
        raise HTTPException(status_code=403, detail="无权授权，只有创建者可以授权")
    
    # 验证被授权用户是否存在
    user_stmt = select(AdminUser).where(AdminUser.username == username)
    target_user = session.exec(user_stmt).first()
    if not target_user:
        raise HTTPException(status_code=404, detail=f"用户 {username} 不存在")
    
    # 检查是否已经授权
    auth_stmt = select(AppAuthorization).where(
        AppAuthorization.app_id == app_id,
        AppAuthorization.username == username
    )
    existing_auth = session.exec(auth_stmt).first()
    if existing_auth:
        raise HTTPException(status_code=400, detail="该用户已被授权")
    
    # 创建授权记录
    authorization = AppAuthorization(
        app_id=app_id,
        username=username,
        granted_by=current_username
    )
    session.add(authorization)
    session.commit()
    
    # 记录日志
    log_admin_action(
        session=session,
        username=current_username,
        event_type="app_authorize",
        app_id=app_id,
        payload={"authorized_user": username},
        message=f"用户 {current_username} 授权用户 {username} 管理应用"
    )
    
    return {
        "success": True,
        "message": f"已成功授权用户 {username} 管理应用"
    }


@router.delete("/apps/{app_id}/authorize/{username}", summary="取消授权")
async def revoke_authorization(
    app_id: str,
    username: str,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    取消用户的授权
    只有应用创建者或 admin 可以取消授权
    """
    # 验证应用是否存在
    statement = select(App).where(App.app_id == app_id)
    app = session.exec(statement).first()
    
    if not app:
        raise HTTPException(status_code=404, detail="应用不存在")
    
    # 权限检查：只有创建者或 admin 可以取消授权
    current_username = current_user.get("sub")
    is_admin = current_user.get("is_admin", False)
    if not is_admin and app.created_by != current_username:
        raise HTTPException(status_code=403, detail="无权取消授权")
    
    # 查找授权记录
    auth_stmt = select(AppAuthorization).where(
        AppAuthorization.app_id == app_id,
        AppAuthorization.username == username
    )
    authorization = session.exec(auth_stmt).first()
    
    if not authorization:
        raise HTTPException(status_code=404, detail="授权记录不存在")
    
    # 删除授权
    session.delete(authorization)
    session.commit()
    
    # 记录日志
    log_admin_action(
        session=session,
        username=current_username,
        event_type="app_revoke_auth",
        app_id=app_id,
        payload={"revoked_user": username},
        message=f"用户 {current_username} 取消了用户 {username} 的授权"
    )
    
    return {
        "success": True,
        "message": f"已取消用户 {username} 的授权"
    }


@router.get("/apps/{app_id}/authorizations", summary="获取应用的授权列表")
async def list_authorizations(
    app_id: str,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    获取应用的所有授权记录
    只有有权限查看该应用的用户才能查看授权列表
    """
    # 验证应用是否存在
    statement = select(App).where(App.app_id == app_id)
    app = session.exec(statement).first()
    
    if not app:
        raise HTTPException(status_code=404, detail="应用不存在")
    
    # 权限检查
    username = current_user.get("sub")
    is_admin = current_user.get("is_admin", False)
    if not check_app_permission(session, app_id, username, is_admin):
        raise HTTPException(status_code=403, detail="无权查看此应用的授权信息")
    
    # 查询授权列表
    auth_stmt = select(AppAuthorization).where(AppAuthorization.app_id == app_id)
    authorizations = session.exec(auth_stmt).all()
    
    return {
        "success": True,
        "data": [
            {
                "id": auth.id,
                "username": auth.username,
                "granted_by": auth.granted_by,
                "created_at": to_api_beijing_iso(auth.created_at, naive="civil")
            }
            for auth in authorizations
        ]
    }


@router.get("/users/available", summary="获取可授权的用户列表")
async def get_available_users(
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    获取可用于授权的用户列表（排除 admin 和当前用户）
    """
    current_username = current_user.get("sub")
    
    # 查询所有非 admin 且不是当前用户的用户
    statement = select(AdminUser).where(
        AdminUser.is_admin == False,
        AdminUser.username != current_username,
        AdminUser.status == 1  # 只返回启用的用户
    )
    users = session.exec(statement).all()
    
    return {
        "success": True,
        "data": [
            {
                "id": user.id,
                "username": user.username,
                "email": user.email
            }
            for user in users
        ]
    }


# ==================== 日志查询接口 ====================

@router.get("/logs", summary="查询行为日志")
async def list_event_logs(
    app_id: str,
    kami_code: Optional[str] = Query(None, description="卡密代码过滤"),
    event_type: Optional[str] = Query(None, description="事件类型过滤"),
    start_date: Optional[str] = Query(None, description="开始日期 YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="结束日期 YYYY-MM-DD"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """查询行为日志（支持多条件过滤和分页）- 分级权限控制"""
    # 验证应用是否存在
    statement_app = select(App).where(App.app_id == app_id)
    app = session.exec(statement_app).first()
    
    if not app:
        raise HTTPException(status_code=404, detail="应用不存在")
    
    # 权限检查：非 admin 只能查看自己有权限的应用的日志
    username = current_user.get("sub")
    is_admin = current_user.get("is_admin", False)
    if not check_app_permission(session, app_id, username, is_admin):
        raise HTTPException(status_code=403, detail="无权查看此应用的日志")
    
    statement = select(EventLog).where(EventLog.app_id == app_id)

    if kami_code:
        statement = statement.where(EventLog.kami_code == kami_code)

    if event_type:
        statement = statement.where(EventLog.event_type == event_type)

    if start_date:
        statement = statement.where(EventLog.created_at >= datetime.fromisoformat(start_date))

    if end_date:
        statement = statement.where(EventLog.created_at <= datetime.fromisoformat(end_date))

    # 按时间倒序
    statement = statement.order_by(EventLog.created_at.desc())

    # 分页
    offset = (page - 1) * page_size
    statement = statement.offset(offset).limit(page_size)

    logs = session.exec(statement).all()

    return {
        "success": True,
        "data": {
            "page": page,
            "page_size": page_size,
            "items": [
                {
                    "id": log.id,
                    "kami_code": log.kami_code,
                    "event_type": log.event_type,
                    "payload": log.payload,
                    "created_at": to_api_beijing_iso(log.created_at, naive="civil")
                }
                for log in logs
            ]
        }
    }


# ==================== 设备管理接口 ====================

@router.get("/devices", summary="获取设备列表")
async def list_devices(
    app_id: str,
    risk_level: Optional[int] = Query(None, description="风险等级过滤"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """获取设备列表（支持风险等级过滤）- 全局共享"""
    # 验证应用是否存在
    statement_app = select(App).where(App.app_id == app_id)
    app = session.exec(statement_app).first()
    
    if not app:
        raise HTTPException(status_code=404, detail="应用不存在")
    
    # 移除权限检查，所有人可以查看所有设备
    statement = select(Device).where(Device.app_id == app_id)

    if risk_level is not None:
        statement = statement.where(Device.risk_level == risk_level)

    # 分页
    offset = (page - 1) * page_size
    statement = statement.offset(offset).limit(page_size)

    devices = session.exec(statement).all()

    return {
        "success": True,
        "data": {
            "page": page,
            "page_size": page_size,
            "items": [
                {
                    "id": device.id,
                    "uuid": device.uuid,
                    "fingerprint": device.fingerprint,
                    "last_ip": device.last_ip,
                    "risk_level": device.risk_level
                }
                for device in devices
            ]
        }
    }


@router.put("/devices/{device_id}/risk", summary="更新设备风险等级")
async def update_device_risk(
    device_id: int,
    risk_level: int,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """更新设备风险等级（0正常，1警告，2黑名单）- 全局共享"""
    statement = select(Device).where(Device.id == device_id)
    device = session.exec(statement).first()

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    # 移除权限检查，所有人可以更新设备风险
    device.risk_level = risk_level
    session.add(device)
    session.commit()

    return {"success": True, "message": "设备风险等级已更新"}


# ==================== 登录接口（简化版）====================

@router.get("/login/public-key", summary="获取登录 AES 密钥")
async def get_login_aes_key():
    """
    获取用于登录加密的 AES 密钥
    前端在登录前调用此接口获取密钥
    """
    try:
        # 使用配置中的固定 AES 密钥（Base64 编码）
        from crypto import CryptoHelper
        
        # 生成或获取固定的 AES 密钥
        aes_key_b64 = settings.LOGIN_AES_KEY
        
        if not aes_key_b64:
            # 如果没有配置，生成一个随机密钥并返回
            import base64
            import os
            aes_key = os.urandom(32)  # 256-bit AES
            aes_key_b64 = base64.b64encode(aes_key).decode('utf-8')
            print(f"警告: 未配置 LOGIN_AES_KEY，使用临时密钥")
        
        print(f"AES 密钥已配置: {'是' if aes_key_b64 else '否'}")
        
        return {
            "success": True,
            "aes_key": aes_key_b64
        }
    except Exception as e:
        print(f"获取 AES 密钥失败: {e}")
        import traceback
        traceback.print_exc()
        raise


@router.post("/login", summary="管理员登录")
async def admin_login(
    request: Request,
    session: Session = Depends(get_session),
    redis_client = Depends(get_redis)
):
    """
    管理员登录接口（带风控 + AES+RSA 混合加密）
    
    风控策略：
    1. IP 限流：每分钟最多 5 次登录请求
    2. 账号锁定：连续失败 3 次锁定 10 分钟
    3. 登录日志：记录所有登录尝试
    
    加密方式：
    - 前端使用 AES 加密用户名和密码
    - 使用 RSA 公钥加密 AES 密钥
    - 后端使用 RSA 私钥解密 AES 密钥，再用 AES 解密数据
    """
    client_ip = request.client.host
    
    # 1. IP 限流检查
    ip_rate_key = f"login_rate:{client_ip}"
    login_attempts = redis_client.get(ip_rate_key)
    
    if login_attempts and int(login_attempts) >= 5:
        # 获取剩余时间
        ttl = redis_client.ttl(ip_rate_key)
        raise HTTPException(
            status_code=429,
            detail=f"IP 请求过于频繁，请 {ttl} 秒后重试"
        )
    
    # 增加 IP 计数
    pipe = redis_client.pipeline()
    pipe.incr(ip_rate_key)
    pipe.expire(ip_rate_key, 60)  # 1 分钟过期
    pipe.execute()
    
    # 2. 解析请求体
    username = None
    password = None
    
    try:
        body = await request.json()
        print(f"收到登录请求 body: {body}")
        
        encrypted_data = body.get('encrypted_data')
        iv = body.get('iv')
        username = body.get('username')
        password = body.get('password')
        
        # 如果是加密请求，使用 AES 解密
        if encrypted_data and iv:
            print(f"收到加密登录请求")
            print(f"encrypted_data length: {len(encrypted_data)}")
            print(f"iv length: {len(iv)}")
            
            from crypto import CryptoHelper
            
            # 获取 AES 密钥
            aes_key_b64 = settings.LOGIN_AES_KEY
            if not aes_key_b64:
                raise HTTPException(status_code=500, detail="服务器配置错误：未配置登录 AES 密钥")
            
            print(f"使用 AES 密钥解密...")
            
            # 使用 CryptoHelper 的 AES 解密方法
            decrypted_data = CryptoHelper.aes_decrypt(
                encrypted_data=encrypted_data,
                key_b64=aes_key_b64,
                iv=iv
            )
            
            print(f"解密成功: {decrypted_data}")
            
            username = decrypted_data.get('username')
            password = decrypted_data.get('password')
            
            if not username or not password:
                raise HTTPException(status_code=400, detail="解密后的数据不完整")
        else:
            # 如果没有提供加密参数，则使用明文（兼容旧版本）
            print(f"使用明文登录: username={username}, password={'***' if password else None}")
            if not username or not password:
                raise HTTPException(status_code=400, detail="缺少用户名或密码")
            
    except json.JSONDecodeError:
        # 如果不是 JSON，尝试从 query params 获取（兼容旧版本）
        print("非 JSON 请求，尝试从 query params 获取")
        pass
    except HTTPException:
        raise
    except Exception as e:
        print(f"解析请求失败: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=f"请求解析失败: {str(e)}")
    
    # 3. 查询用户
    statement = select(AdminUser).where(AdminUser.username == username)
    user = session.exec(statement).first()
    
    # 记录登录日志
    log_data = {
        "username": username,
        "ip": client_ip,
        "timestamp": to_api_beijing_iso(get_now(), naive="civil"),
        "user_agent": request.headers.get("user-agent", "")
    }
    
    # 如果没有用户，创建默认管理员
    if not user:
        # 检查是否是默认账号
        if username == "admin" and password == "admin123":
            password_hash = hash_password(password)
            user = AdminUser(
                username=username,
                password_hash=password_hash,
                email="admin@example.com",
                is_admin=True,  # 默认管理员
                status=1,
                failed_attempts=0
            )
            session.add(user)
            session.commit()
            session.refresh(user)
            log_data["success"] = True
            log_data["message"] = "首次登录，自动创建账号"
        else:
            log_data["success"] = False
            log_data["message"] = "用户名不存在"
            # 记录失败日志到 Redis
            _record_login_log(redis_client, log_data)
            # 记录到数据库
            try:
                admin_event_log = EventLog(
                    app_id="admin",
                    kami_code=None,
                    event_type="admin_login",
                    ip_address=client_ip,
                    device_uuid=None,
                    user_agent=request.headers.get("user-agent", ""),
                    status=0,
                    message=f"管理员登录失败：用户名 {username} 不存在",
                    payload=None
                )
                session.add(admin_event_log)
                session.commit()
            except Exception as e:
                print(f"Failed to record admin login log: {e}")
            raise HTTPException(status_code=401, detail="用户名或密码错误")
    else:
        # 4. 检查账号是否被锁定
        if user.locked_until:
            # get_now() 返回带时区的时间，需要去掉时区信息后比较
            now_naive = get_now().replace(tzinfo=None)
            if now_naive < user.locked_until:
                remaining = (user.locked_until - now_naive).seconds
            log_data["success"] = False
            log_data["message"] = f"账号已锁定，剩余 {remaining} 秒"
            _record_login_log(redis_client, log_data)
            # 记录到数据库
            try:
                admin_event_log = EventLog(
                    app_id="admin",
                    kami_code=None,
                    event_type="admin_login",
                    ip_address=client_ip,
                    device_uuid=None,
                    user_agent=request.headers.get("user-agent", ""),
                    status=0,
                    message=f"管理员 {username} 登录失败：账号已锁定",
                    payload=None
                )
                session.add(admin_event_log)
                session.commit()
            except Exception as e:
                print(f"Failed to record admin login log: {e}")
            raise HTTPException(
                status_code=423,
                detail=f"账号已被锁定，请 {(remaining // 60) + 1} 分钟后重试"
            )
        
        # 5. 验证密码
        if not verify_password(password, user.password_hash):
            # 密码错误，增加失败次数
            user.failed_attempts += 1
            
            # 如果失败次数达到 3 次，锁定 10 分钟
            if user.failed_attempts >= 3:
                # get_now() 返回带时区的时间，需要去掉时区信息后存入数据库
                user.locked_until = get_now().replace(tzinfo=None) + timedelta(minutes=10)
                log_data["success"] = False
                log_data["message"] = f"密码错误，账号已锁定 10 分钟"
                _record_login_log(redis_client, log_data)
                session.add(user)
                session.commit()
                raise HTTPException(
                    status_code=423,
                    detail="密码错误次数过多，账号已锁定 10 分钟"
                )
            else:
                remaining_attempts = 3 - user.failed_attempts
                log_data["success"] = False
                log_data["message"] = f"密码错误，还剩 {remaining_attempts} 次机会"
                _record_login_log(redis_client, log_data)
                session.add(user)
                session.commit()
                raise HTTPException(
                    status_code=401,
                    detail=f"用户名或密码错误，还剩 {remaining_attempts} 次机会"
                )
        
        # 检查状态
        if user.status != 1:
            log_data["success"] = False
            log_data["message"] = "账号已被禁用"
            _record_login_log(redis_client, log_data)
            raise HTTPException(status_code=403, detail="账号已被禁用")
        
        # 登录成功，重置失败次数
        user.failed_attempts = 0
        user.locked_until = None
        # get_now() 返回带时区的时间，需要去掉时区信息后存入数据库
        user.last_login = get_now().replace(tzinfo=None)
        log_data["success"] = True
        log_data["message"] = "登录成功"
        session.add(user)
        session.commit()
    
    # 记录成功日志
    _record_login_log(redis_client, log_data)
    
    # 同时记录到数据库
    try:
        admin_event_log = EventLog(
            app_id="admin",  # 管理员使用特殊 app_id
            kami_code=None,
            event_type="admin_login",
            ip_address=client_ip,
            device_uuid=None,
            user_agent=request.headers.get("user-agent", ""),
            status=1,
            message=f"管理员 {username} 登录成功",
            payload=json.dumps({"user_id": user.id}, ensure_ascii=False)
        )
        session.add(admin_event_log)
        session.commit()
    except Exception as e:
        print(f"Failed to record admin login log: {e}")
    
    # 生成 Token
    token = create_access_token(data={"sub": username, "user_id": user.id, "is_admin": user.is_admin})
    return {
        "success": True,
        "token": token,
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "user_info": {
            "username": user.username,
            "email": user.email,
            "is_admin": user.is_admin,
            "last_login": to_api_beijing_iso(user.last_login, naive="civil")
            if user.last_login
            else None
        }
    }


def _record_login_log(redis_client, log_data: dict):
    """记录登录日志到 Redis（保留最近 100 条）"""
    import json
    log_key = "login_logs"
    redis_client.lpush(log_key, json.dumps(log_data, ensure_ascii=False))
    redis_client.ltrim(log_key, 0, 99)  # 只保留最近 100 条


@router.get("/login-logs", summary="获取登录日志")
async def get_login_logs(
    limit: int = Query(50, ge=1, le=100, description="返回条数"),
    current_user: dict = Depends(get_current_user),
    redis_client = Depends(get_redis)
):
    """获取最近的登录日志（Redis）"""
    import json
    log_key = "login_logs"
    logs = redis_client.lrange(log_key, 0, limit - 1)
    
    return {
        "success": True,
        "data": [json.loads(log) for log in logs]
    }


@router.get("/event-logs", summary="获取事件日志")
async def get_event_logs(
    event_type: Optional[str] = Query(None, description="事件类型过滤"),
    app_id: Optional[str] = Query(None, description="应用ID过滤"),
    status: Optional[int] = Query(None, description="状态过滤：1成功，0失败"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页条数"),
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """获取事件日志列表（数据库）- 分级权限控制"""
    from sqlmodel import func
    
    # 构建查询条件
    conditions = []
    
    # 如果指定了 app_id，进行权限检查
    if app_id:
        # 验证应用是否存在
        statement_app = select(App).where(App.app_id == app_id)
        app = session.exec(statement_app).first()
        
        if not app:
            raise HTTPException(status_code=404, detail="应用不存在")
        
        # 权限检查：非 admin 只能查看自己有权限的应用的日志
        username = current_user.get("sub")
        is_admin = current_user.get("is_admin", False)
        if not check_app_permission(session, app_id, username, is_admin):
            raise HTTPException(status_code=403, detail="无权查看此应用的日志")
        
        # 添加应用 ID 过滤条件
        conditions.append(EventLog.app_id == app_id)
    else:
        # 如果没有指定 app_id，需要根据用户权限过滤
        username = current_user.get("sub")
        is_admin = current_user.get("is_admin", False)
        
        if not is_admin:
            # 非 admin 用户：获取其有权限的所有应用 ID
            # 1. 自己创建的应用
            created_apps = session.exec(
                select(App.app_id).where(App.created_by == username)
            ).all()
            
            # 2. 被授权的应用
            authorized_apps = session.exec(
                select(AppAuthorization.app_id).where(
                    AppAuthorization.username == username
                )
            ).all()
            
            # 合并应用 ID 列表
            allowed_app_ids = list(set(created_apps + authorized_apps))
            
            if not allowed_app_ids:
                # 没有任何权限，返回空列表
                return {
                    "success": True,
                    "data": [],
                    "total": 0,
                    "page": page,
                    "page_size": page_size,
                    "total_pages": 0
                }
            
            # 添加应用 ID 过滤条件
            conditions.append(EventLog.app_id.in_(allowed_app_ids))
    
    # 其他过滤条件
    if event_type:
        conditions.append(EventLog.event_type == event_type)
    if status is not None:
        conditions.append(EventLog.status == status)
    
    # 查询总数
    count_statement = select(func.count(EventLog.id))
    if conditions:
        count_statement = count_statement.where(*conditions)
    total = session.exec(count_statement).one()
    
    # 查询数据
    statement = select(EventLog)
    if conditions:
        statement = statement.where(*conditions)
    statement = statement.order_by(EventLog.created_at.desc())
    statement = statement.offset((page - 1) * page_size).limit(page_size)
    
    logs = session.exec(statement).all()
    
    # 获取所有涉及的应用ID，批量查询应用名称
    app_ids = list(set(log.app_id for log in logs if log.app_id))
    apps_map = {}
    if app_ids:
        apps_statement = select(App).where(App.app_id.in_(app_ids))
        apps = session.exec(apps_statement).all()
        apps_map = {app.app_id: app.name for app in apps}
    
    return {
        "success": True,
        "data": [
            {
                "id": log.id,
                "app_id": log.app_id,
                "app_name": apps_map.get(log.app_id, "未知应用"),
                "kami_code": log.kami_code,
                "event_type": log.event_type,
                "ip_address": log.ip_address,
                "device_uuid": log.device_uuid,
                "user_agent": log.user_agent,
                "status": log.status,
                "message": log.message,
                "payload": log.payload,
                "created_at": to_api_beijing_iso(log.created_at, naive="civil")
            }
            for log in logs
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size
    }


# ==================== 管理员账号管理 ====================

@router.get("/users", summary="获取管理员列表")
async def list_admin_users(
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """获取所有管理员账号列表（所有人都可以查看，但非 admin 不能操作他人）"""
    statement = select(AdminUser)
    users = session.exec(statement).all()
    
    return {
        "success": True,
        "data": [
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "phone": user.phone,
                "is_admin": user.is_admin,
                "status": user.status,
                "created_at": to_api_beijing_iso(user.created_at, naive="civil"),
                "last_login": to_api_beijing_iso(user.last_login, naive="civil")
                if user.last_login
                else None
            }
            for user in users
        ]
    }


@router.post("/users", summary="创建管理员账号")
async def create_admin_user(
    username: str,
    password: str,
    email: Optional[str] = None,
    phone: Optional[str] = None,
    is_admin: bool = False,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """创建新的管理员账号（只有 admin 可以创建）"""
    # 权限检查：只有 admin 可以创建用户
    if not current_user.get("is_admin", False):
        raise HTTPException(status_code=403, detail="无权创建用户，需要管理员权限")
    
    # 检查用户名是否已存在
    statement = select(AdminUser).where(AdminUser.username == username)
    existing_user = session.exec(statement).first()
    
    if existing_user:
        raise HTTPException(status_code=400, detail="用户名已存在")
    
    # 密码哈希
    password_hash = hash_password(password)
    
    # 创建用户
    user = AdminUser(
        username=username,
        password_hash=password_hash,
        email=email,
        phone=phone,
        is_admin=is_admin,
        status=1
    )
    
    session.add(user)
    session.commit()
    session.refresh(user)
    
    return {
        "success": True,
        "message": "管理员账号创建成功",
        "data": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "phone": user.phone,
            "is_admin": user.is_admin,
            "status": user.status
        }
    }


@router.put("/users/{user_id}", summary="更新管理员账号")
async def update_admin_user(
    user_id: int,
    email: Optional[str] = None,
    phone: Optional[str] = None,
    status: Optional[int] = None,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """更新管理员账号信息（只有 admin 可以更新他人，普通用户只能更新自己）"""
    statement = select(AdminUser).where(AdminUser.id == user_id)
    user = session.exec(statement).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    # 权限检查：非 admin 只能修改自己的信息
    username = current_user.get("sub")
    is_admin = current_user.get("is_admin", False)
    if not is_admin and user.username != username:
        raise HTTPException(status_code=403, detail="无权修改其他用户的信息")
    
    # 防止禁用自己
    if status is not None and user.username == username and status == 0:
        raise HTTPException(status_code=400, detail="不能禁用当前登录的账号")
    
    # 非 admin 不能修改 is_admin、status 等关键字段
    if not is_admin:
        # 普通用户只能修改 email 和 phone
        if email is not None:
            user.email = email
        if phone is not None:
            user.phone = phone
    else:
        # admin 可以修改所有字段
        if email is not None:
            user.email = email
        if phone is not None:
            user.phone = phone
        if status is not None:
            user.status = status
    
    session.add(user)
    session.commit()
    
    # 记录日志
    log_admin_action(
        session=session,
        username=current_user.get("sub"),
        event_type="user_update",
        payload={"target_user": user.username, "fields": [k for k, v in {"email": email, "phone": phone, "status": status}.items() if v is not None]},
        message=f"用户 {current_user.get('sub')} 更新了用户 {user.username} 的信息"
    )
    
    return {"success": True, "message": "更新成功"}


@router.put("/users/{user_id}/password", summary="重置密码")
async def reset_password(
    user_id: int,
    new_password: str,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """重置管理员密码（只有 admin 可以重置他人密码，普通用户只能重置自己）"""
    statement = select(AdminUser).where(AdminUser.id == user_id)
    user = session.exec(statement).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    # 权限检查：非 admin 只能修改自己的密码
    username = current_user.get("sub")
    is_admin = current_user.get("is_admin", False)
    if not is_admin and user.username != username:
        raise HTTPException(status_code=403, detail="无权修改其他用户的密码")
    
    # 密码哈希
    user.password_hash = hash_password(new_password)
    session.add(user)
    session.commit()
    
    # 记录日志
    log_admin_action(
        session=session,
        username=username,
        event_type="password_reset",
        payload={"target_user": user.username},
        message=f"用户 {username} 重置了用户 {user.username} 的密码"
    )
    
    return {"success": True, "message": "密码重置成功"}


@router.delete("/users/{user_id}", summary="删除管理员账号")
async def delete_admin_user(
    user_id: int,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """删除管理员账号（只有 admin 可以删除）"""
    # 权限检查：只有 admin 可以删除用户
    if not current_user.get("is_admin", False):
        raise HTTPException(status_code=403, detail="无权删除用户，需要管理员权限")
    
    statement = select(AdminUser).where(AdminUser.id == user_id)
    user = session.exec(statement).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    # 防止删除自己
    if user.username == current_user.get("sub"):
        raise HTTPException(status_code=400, detail="不能删除当前登录的账号")
    
    session.delete(user)
    session.commit()
    
    # 记录日志
    log_admin_action(
        session=session,
        username=current_user.get("sub"),
        event_type="user_delete",
        payload={"deleted_user": user.username},
        message=f"用户 {current_user.get('sub')} 删除了用户 {user.username}"
    )
    
    return {"success": True, "message": "删除成功"}
