-- Youzi Kami 数据库初始化脚本

CREATE DATABASE IF NOT EXISTS youzi_kami CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE youzi_kami;

-- 管理员用户表
CREATE TABLE IF NOT EXISTS admin_users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(64) UNIQUE NOT NULL,
    password_hash VARCHAR(256) NOT NULL,
    email VARCHAR(128) DEFAULT NULL,
    phone VARCHAR(32) DEFAULT NULL,
    status INT DEFAULT 1 COMMENT '1启用，0禁用',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_login DATETIME DEFAULT NULL,
    failed_attempts INT DEFAULT 0 COMMENT '连续失败次数',
    locked_until DATETIME DEFAULT NULL COMMENT '锁定到期时间',
    INDEX idx_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 应用表
CREATE TABLE IF NOT EXISTS apps (
    id INT AUTO_INCREMENT PRIMARY KEY,
    app_id VARCHAR(64) UNIQUE NOT NULL,
    name VARCHAR(128) NOT NULL,
    app_secret VARCHAR(128) NOT NULL,
    rsa_public_key TEXT NOT NULL,
    rsa_private_key TEXT NOT NULL,
    status INT DEFAULT 1 COMMENT '1启用，0禁用',
    INDEX idx_app_id (app_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 卡密表
CREATE TABLE IF NOT EXISTS kamis (
    id INT AUTO_INCREMENT PRIMARY KEY,
    app_id VARCHAR(64) NOT NULL,
    kami_code VARCHAR(128) UNIQUE NOT NULL,
    kami_type ENUM('day', 'month', 'lifetime', 'points') NOT NULL,
    status ENUM('unused', 'active', 'frozen') DEFAULT 'unused',
    bind_uuid VARCHAR(128) DEFAULT NULL,
    activate_time DATETIME DEFAULT NULL COMMENT '激活时间',
    expire_time DATETIME DEFAULT NULL,
    FOREIGN KEY (app_id) REFERENCES apps(app_id) ON DELETE CASCADE,
    INDEX idx_app_id (app_id),
    INDEX idx_kami_code (kami_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 设备风控表
CREATE TABLE IF NOT EXISTS devices (
    id INT AUTO_INCREMENT PRIMARY KEY,
    app_id VARCHAR(64) NOT NULL,
    uuid VARCHAR(128) NOT NULL,
    fingerprint VARCHAR(256) NOT NULL,
    last_ip VARCHAR(64) DEFAULT NULL,
    risk_level INT DEFAULT 0 COMMENT '0正常，1警告，2黑名单',
    FOREIGN KEY (app_id) REFERENCES apps(app_id) ON DELETE CASCADE,
    INDEX idx_app_id (app_id),
    INDEX idx_uuid (uuid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 数据上报表
CREATE TABLE IF NOT EXISTS event_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    app_id VARCHAR(64) NOT NULL,
    kami_code VARCHAR(128) DEFAULT NULL,
    event_type VARCHAR(64) NOT NULL COMMENT 'login/activate/verify/heartbeat/admin_login',
    ip_address VARCHAR(64) DEFAULT NULL COMMENT 'IP地址',
    device_uuid VARCHAR(128) DEFAULT NULL COMMENT '设备UUID',
    user_agent TEXT DEFAULT NULL COMMENT 'User-Agent',
    payload TEXT DEFAULT NULL COMMENT 'JSON字符串',
    status INT DEFAULT 1 COMMENT '1成功，0失败',
    message TEXT DEFAULT NULL COMMENT '消息描述',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (app_id) REFERENCES apps(app_id) ON DELETE CASCADE,
    INDEX idx_app_id (app_id),
    INDEX idx_kami_code (kami_code),
    INDEX idx_event_type (event_type),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
