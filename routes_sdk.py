"""
SDK 核心接口路由
包含卡密验证和行为上报接口
"""

from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException, Request
from sqlmodel import Session, select
from database import engine, get_session
from models import Kami, Device, EventLog, KamiStatus, KamiType, get_now
from datetime_utils import to_api_beijing_iso
from dependencies import get_decrypted_data
from redis_client import get_redis
from crypto import CryptoHelper
import json
import base64
import os

router = APIRouter(prefix="/api/v1/sdk", tags=["SDK"])


def encrypt_response(data: dict, app_secret: str) -> dict:
    """
    加密响应数据
    
    Args:
        data: 响应数据字典
        app_secret: 应用密钥（用于生成签名）
        
    Returns:
        加密后的响应字典
    """
    import hashlib
    import hmac
    import time
    from cryptography.fernet import Fernet
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.primitives import padding
    
    # 将数据转为 JSON
    json_data = json.dumps(data, ensure_ascii=False).encode('utf-8')
    
    # 生成随机 AES 密钥和 IV
    aes_key = os.urandom(16)
    aes_iv = os.urandom(16)
    
    # AES 加密
    padder = padding.PKCS7(128).padder()
    padded_data = padder.update(json_data) + padder.finalize()
    
    cipher = Cipher(algorithms.AES(aes_key), modes.CBC(aes_iv))
    encryptor = cipher.encryptor()
    encrypted_data = encryptor.update(padded_data) + encryptor.finalize()
    
    # 生成时间戳和随机数
    timestamp = int(time.time())
    nonce = hashlib.md5(f"{time.time()}{os.urandom(8).hex()}".encode()).hexdigest()[:16]
    
    # 生成 HMAC-SHA256 签名
    sign_str = f"{timestamp}{nonce}{base64.b64encode(encrypted_data).decode()}"
    signature = hmac.new(
        app_secret.encode('utf-8'),
        sign_str.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    
    return {
        "encrypted": True,
        "timestamp": timestamp,
        "nonce": nonce,
        "sign": signature,
        "encrypted_key": base64.b64encode(aes_key).decode(),
        "encrypted_data": base64.b64encode(encrypted_data).decode(),
        "iv": base64.b64encode(aes_iv).decode()
    }


@router.get("/public-key")
async def get_public_key(
    app_id: str,
    session: Session = Depends(get_session)
):
    """
    获取应用 RSA 公钥
    
    Args:
        app_id: 应用ID
        
    Returns:
        RSA 公钥字符串
    """
    from sqlmodel import select
    from models import App
    
    # 查询应用
    statement = select(App).where(App.app_id == app_id)
    app = session.exec(statement).first()
    
    if not app:
        raise HTTPException(status_code=404, detail="应用不存在")
    
    if app.status != 1:
        raise HTTPException(status_code=403, detail="应用已禁用")
    
    return {
        "success": True,
        "public_key": app.rsa_public_key
    }


def calculate_expire_time(kami_type: KamiType) -> Optional[datetime]:
    """根据卡密类型计算到期时间"""
    # get_now() 返回带时区的时间，需要去掉时区信息后存入数据库
    now = get_now().replace(tzinfo=None)

    if kami_type == KamiType.day:
        return now + timedelta(days=1)
    elif kami_type == KamiType.month:
        return now + timedelta(days=30)
    elif kami_type == KamiType.lifetime:
        return None  # 永久有效
    elif kami_type == KamiType.points:
        return now + timedelta(days=365)  # 积分型默认1年

    return None


@router.post("/verify")
async def verify_kami(
    request: Request,
    data: dict = Depends(get_decrypted_data),
    session: Session = Depends(get_session),
    redis_client = Depends(get_redis)
):
    """
    卡密验证接口
    
    首次验证：绑定设备并激活卡密
    非首次验证：校验设备指纹是否一致
    """
    kami_code = data.get("kami")
    uuid = data.get("uuid", "")  # 兼容旧版本，可能为空
    fingerprint = data.get("fingerprint")
    app_info = data.get("_app_info", {})
    app_id = app_info.get("app_id")
    
    # 获取请求信息
    client_ip = request.client.host
    user_agent = request.headers.get("user-agent", "")

    if not all([kami_code, fingerprint]):
        raise HTTPException(status_code=400, detail="Missing required fields: kami and fingerprint")

    # 查询卡密
    statement = select(Kami).where(Kami.kami_code == kami_code, Kami.app_id == app_id)
    kami = session.exec(statement).first()

    if not kami:
        # 记录失败日志
        _record_event_log(session, app_id, kami_code, "verify", client_ip, uuid, user_agent, 
                         status=0, message="卡密不存在")
        response_data = {"success": False, "message": "卡密不存在"}
        return encrypt_response(response_data, app_info.get("app_secret", ""))

    if kami.status == KamiStatus.frozen:
        # 记录失败日志
        _record_event_log(session, app_id, kami_code, "verify", client_ip, uuid, user_agent,
                         status=0, message="卡密已被冻结")
        response_data = {"success": False, "message": "卡密已被冻结"}
        return encrypt_response(response_data, app_info.get("app_secret", ""))

    # 检查 Redis 缓存的设备绑定信息
    cache_key = f"device_bind:{kami_code}"
    cached_bind = redis_client.hgetall(cache_key)

    # 首次验证：绑定设备
    if kami.status == KamiStatus.unused:
        # 检查设备是否已被拉黑（通过指纹）
        existing_device = session.exec(
            select(Device).where(
                Device.app_id == app_id,
                Device.fingerprint == fingerprint
            )
        ).first()
        
        if existing_device and existing_device.risk_level == 2:
            # 设备在黑名单中，拒绝激活
            _record_event_log(session, app_id, kami_code, "activate", client_ip, uuid, user_agent,
                             status=0, message="设备已被拉黑，禁止激活")
            response_data = {
                "success": False,
                "message": "该设备已被加入黑名单，禁止激活卡密"
            }
            return encrypt_response(response_data, app_info.get("app_secret", ""))
        
        # 计算到期时间
        expire_time = calculate_expire_time(kami.kami_type)

        # 更新卡密状态
        kami.status = KamiStatus.active
        kami.bind_uuid = uuid if uuid else fingerprint  # 如果没有uuid则使用指纹作为标识
        # get_now() 返回带时区的时间，需要去掉时区信息后存入数据库
        kami.activate_time = get_now().replace(tzinfo=None)  # 记录激活时间
        kami.expire_time = expire_time
        session.add(kami)

        # 创建设备记录
        device = Device(
            app_id=app_id,
            uuid=uuid if uuid else fingerprint,  # 如果没有uuid则使用指纹
            fingerprint=fingerprint,
            last_ip=client_ip,
            risk_level=0
        )
        session.add(device)

        # 缓存设备绑定信息到 Redis
        redis_client.hset(cache_key, mapping={
            "uuid": uuid if uuid else fingerprint,
            "fingerprint": fingerprint
        })
        redis_client.expire(cache_key, 86400 * 365)  # 缓存1年

        session.commit()
        
        # 记录激活日志
        _record_event_log(session, app_id, kami_code, "activate", client_ip, uuid, user_agent,
                         status=1, message=f"卡密激活成功，类型：{kami.kami_type.value}")

        response_data = {
            "success": True,
            "message": "验证成功",
            "kami_type": kami.kami_type.value,
            "expire_time": to_api_beijing_iso(expire_time, naive="civil")
        }
        return encrypt_response(response_data, app_info.get("app_secret", ""))

    # 非首次验证：检查设备绑定
    if cached_bind:
        cached_uuid = cached_bind.get("uuid")
        cached_fingerprint = cached_bind.get("fingerprint")

        # 主要检查指纹匹配，UUID作为辅助验证
        if fingerprint != cached_fingerprint:
            # 记录失败日志
            _record_event_log(session, app_id, kami_code, "verify", client_ip, uuid, user_agent,
                             status=0, message="设备指纹不匹配")
            response_data = {
                "success": False,
                "message": "设备指纹不匹配，禁止在其他设备使用"
            }
            return encrypt_response(response_data, app_info.get("app_secret", ""))
        
        # 如果有UUID，也检查UUID匹配
        if uuid and cached_uuid and uuid != cached_uuid:
            # 记录警告日志，但允许通过（因为指纹已匹配）
            _record_event_log(session, app_id, kami_code, "verify", client_ip, uuid, user_agent,
                             status=1, message="设备UUID变更但指纹匹配")
    else:
        # 缓存失效，从数据库查询
        statement = select(Device).where(
            Device.app_id == app_id,
            Device.fingerprint == fingerprint
        )
        device = session.exec(statement).first()

        if not device:
            # 记录失败日志
            _record_event_log(session, app_id, kami_code, "verify", client_ip, uuid, user_agent,
                             status=0, message="设备未注册")
            response_data = {
                "success": False,
                "message": "设备未注册"
            }
            return encrypt_response(response_data, app_info.get("app_secret", ""))

        # 重新缓存
        redis_client.hset(cache_key, mapping={
            "uuid": device.uuid,
            "fingerprint": device.fingerprint
        })
        redis_client.expire(cache_key, 86400 * 365)
    
    # 检查设备风险等级
    device_statement = select(Device).where(
        Device.app_id == app_id,
        Device.fingerprint == fingerprint
    )
    device = session.exec(device_statement).first()
    
    if device and device.risk_level == 2:
        # 设备在黑名单中，拒绝验证
        _record_event_log(session, app_id, kami_code, "verify", client_ip, uuid, user_agent,
                         status=0, message="设备已被拉黑")
        response_data = {
            "success": False,
            "message": "该设备已被加入黑名单，禁止使用"
        }
        return encrypt_response(response_data, app_info.get("app_secret", ""))
    
    if device and device.risk_level == 1:
        # 设备被警告，记录日志但允许使用
        _record_event_log(session, app_id, kami_code, "verify", client_ip, uuid, user_agent,
                         status=1, message="设备处于警告状态")

    # 检查是否过期
    if kami.expire_time:
        # get_now() 返回带时区的时间，需要去掉时区信息后比较
        now_naive = get_now().replace(tzinfo=None)
        if now_naive > kami.expire_time:
            # 记录失败日志
            _record_event_log(session, app_id, kami_code, "verify", client_ip, uuid, user_agent,
                             status=0, message="卡密已过期")
            response_data = {"success": False, "message": "卡密已过期"}
            return encrypt_response(response_data, app_info.get("app_secret", ""))
    
    # 记录成功验证日志
    _record_event_log(session, app_id, kami_code, "verify", client_ip, uuid, user_agent,
                     status=1, message="验证成功")

    response_data = {
        "success": True,
        "message": "验证成功",
        "kami_type": kami.kami_type.value,
        "expire_time": to_api_beijing_iso(kami.expire_time, naive="civil")
    }
    return encrypt_response(response_data, app_info.get("app_secret", ""))


@router.post("/report")
async def report_event(
    background_tasks: BackgroundTasks,
    data: dict = Depends(get_decrypted_data),
    session: Session = Depends(get_session)
):
    """
    行为数据上报接口
    使用 BackgroundTasks 异步写入数据库，保证高并发低延迟（后台落库在独立 session 中完成）。
    """
    kami_code = data.get("kami")
    event_type = data.get("event_type")
    extra_data = data.get("extra_data", {})
    app_info = data.get("_app_info", {})
    app_id = app_info.get("app_id")

    if not all([kami_code, event_type]):
        raise HTTPException(status_code=400, detail="Missing required fields")

    # 验证卡密是否存在
    statement = select(Kami).where(Kami.kami_code == kami_code, Kami.app_id == app_id)
    kami = session.exec(statement).first()

    if not kami:
        response_data = {"success": False, "message": "卡密不存在"}
        return encrypt_response(response_data, app_info.get("app_secret", ""))

    # 异步写入数据库（新会话在 save_event_log 内打开）
    background_tasks.add_task(
        save_event_log,
        app_id=app_id,
        kami_code=kami_code,
        event_type=event_type,
        payload=extra_data,
    )

    response_data = {"success": True, "message": "上报成功"}
    return encrypt_response(response_data, app_info.get("app_secret", ""))


def save_event_log(
    app_id: str,
    kami_code: str,
    event_type: str,
    payload: dict,
):
    """
    后台任务：保存事件日志到数据库（自管会话，勿复用请求内的 Depends session）。
    """
    try:
        with Session(engine) as session:
            event_log = EventLog(
                app_id=app_id,
                kami_code=kami_code,
                event_type=event_type,
                payload=json.dumps(payload, ensure_ascii=False)
            )
            session.add(event_log)
            session.commit()
    except Exception as e:
        print(f"save_event_log failed: {e}")


def _record_event_log(
    session: Session,
    app_id: str,
    kami_code: Optional[str],
    event_type: str,
    ip_address: Optional[str] = None,
    device_uuid: Optional[str] = None,
    user_agent: Optional[str] = None,
    status: int = 1,
    message: Optional[str] = None,
    payload: Optional[dict] = None
):
    """
    记录事件日志的辅助函数
    
    Args:
        session: 数据库会话
        app_id: 应用ID
        kami_code: 卡密代码（可选）
        event_type: 事件类型
        ip_address: IP地址
        device_uuid: 设备UUID
        user_agent: User-Agent
        status: 状态（1成功，0失败）
        message: 消息描述
        payload: 额外数据
    """
    try:
        event_log = EventLog(
            app_id=app_id,
            kami_code=kami_code,
            event_type=event_type,
            ip_address=ip_address,
            device_uuid=device_uuid,
            user_agent=user_agent,
            status=status,
            message=message,
            payload=json.dumps(payload, ensure_ascii=False) if payload else None
        )
        session.add(event_log)
        session.commit()
    except Exception as e:
        # 日志记录失败不影响主流程
        print(f"Failed to record event log: {e}")
