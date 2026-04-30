/**
 * 加密工具函数
 * 用于登录等敏感信息的 AES 加密
 */
import CryptoJS from 'crypto-js'

/**
 * 纯 AES 加密（用于登录）
 * @param {object} data - 要加密的业务数据
 * @param {string} keyBase64 - Base64 编码的 AES 密钥
 * @returns {object} - 包含 encrypted_data 和 iv 的对象
 */
export function aesEncryptForLogin(data, keyBase64) {
  // 解码 Base64 密钥
  const key = CryptoJS.enc.Base64.parse(keyBase64)
  
  // 将数据转为 JSON 字符串
  const dataStr = typeof data === 'string' ? data : JSON.stringify(data)
  
  // 生成随机 IV
  const iv = CryptoJS.lib.WordArray.random(16)
  
  // 使用 AES-CBC 模式加密
  const encrypted = CryptoJS.AES.encrypt(dataStr, key, {
    iv: iv,
    mode: CryptoJS.mode.CBC,
    padding: CryptoJS.pad.Pkcs7
  })
  
  return {
    encrypted_data: encrypted.ciphertext.toString(CryptoJS.enc.Base64),
    iv: iv.toString(CryptoJS.enc.Base64)
  }
}

/**
 * 获取应用公钥
 * @param {string} appId - 应用 ID
 * @param {string} baseUrl - API 基础 URL
 * @returns {Promise<string>} - RSA 公钥
 */
export async function getAppPublicKey(appId, baseUrl) {
  try {
    const response = await fetch(`${baseUrl}/api/v1/admin/apps`)
    if (!response.ok) {
      throw new Error('获取应用列表失败')
    }
    
    const result = await response.json()
    const app = result.data.find(a => a.app_id === appId)
    
    if (!app || !app.rsa_public_key) {
      throw new Error('未找到应用或公钥')
    }
    
    return app.rsa_public_key
  } catch (error) {
    console.error('获取公钥失败:', error)
    throw error
  }
}
