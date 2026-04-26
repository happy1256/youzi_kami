<template>
  <div
    class="login-page"
    :class="{ 'login-page--photo': !!loginBgUrl }"
    :style="pageStyle"
  >
    <el-button
      class="login-theme-fab yz-no-burst"
      :icon="themeStore.isDark ? Sunny : Moon"
      text
      circle
      :aria-label="themeStore.isDark ? '切到浅色' : '切到暗色'"
      @click="themeStore.toggle()"
    />

    <div class="login-left">
      <div class="login-left__inner">
        <header class="login-brand">
          <img
            class="login-brand__logo"
            :src="`${publicBase}static/brand-logo.svg`"
            alt="柚子卡密"
            width="48"
            height="48"
          />
          <div>
            <h1 class="login-brand__name">柚子卡密</h1>
            <p class="login-brand__sub">管理后台</p>
          </div>
        </header>
        <p class="login-intro">
          柚子卡密围绕「卡密防伪造、防重放、全链路可审计」设计。后端集成 RSA（2048 位）、AES
          与 HMAC-SHA256 等能力，用于关键接口的签名、敏感信息保护与传输校验，降低被篡改、盗用与重放调用的风险。业务侧为每个应用分配
          AppID / App
          Secret，多租户数据隔离；卡密在生成、发放、激活与核销全程留痕。本管理端用于卡密与授权的全生命周期管理、设备与行为审计，并可通过官方
          Python、JavaScript SDK 对接，支持 Docker 部署。MySQL 持久化、Redis 作缓存，管理接口基于
          FastAPI 提供。
        </p>
        <ul class="login-highlights">
          <li v-for="(h, i) in highlights" :key="i">
            <el-icon class="login-highlights__icon" :size="20"><component :is="h.icon" /></el-icon>
            <span>{{ h.text }}</span>
          </li>
        </ul>
      </div>
    </div>

    <div class="login-right">
      <div class="login-glass">
        <div class="login-mascot" :class="{ 'is-typing': loginForm.password.length > 0 }" aria-hidden="true">
          <img :src="`${publicBase}static/brand-logo.svg`" alt="" width="56" height="56" />
        </div>
        <h2 class="login-glass__title">欢迎回来</h2>
        <p class="login-glass__desc">使用管理员账号登录</p>

        <el-form
          ref="loginFormRef"
          :model="loginForm"
          :rules="rules"
          label-position="top"
          class="login-form"
          @submit.prevent
        >
          <el-form-item label="账号" prop="username">
            <el-input
              v-model="loginForm.username"
              placeholder="请输入用户名"
              :prefix-icon="User"
              size="large"
              clearable
            />
          </el-form-item>
          <el-form-item label="密码" prop="password">
            <el-input
              v-model="loginForm.password"
              type="password"
              placeholder="请输入密码"
              :prefix-icon="Lock"
              size="large"
              show-password
              @keyup.enter="handleLogin"
            />
          </el-form-item>
          <div class="login-form__row">
            <el-checkbox v-model="rememberMe">记住我</el-checkbox>
            <el-button link type="primary" class="login-forgot" @click="onForgot">忘记密码？</el-button>
          </div>
          <el-button
            type="primary"
            :loading="loading"
            class="login-submit"
            @click="handleLogin"
          >
            登 录
          </el-button>
        </el-form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  User,
  Lock,
  Key,
  Document,
  Monitor,
  Link,
  Setting,
  Moon,
  Sunny,
  View
} from '@element-plus/icons-vue'
import { useUserStore } from '../stores/user'
import { useThemeStore } from '../stores/theme'

const router = useRouter()
const userStore = useUserStore()
const themeStore = useThemeStore()

// 保存登录前的主题状态
let previousThemeState = null

const R_KEY = 'youzi-remember-username'
const R_FLAG = 'youzi-remember-me'

const loginFormRef = ref(null)
const loading = ref(false)
const rememberMe = ref(true)
const loginBgUrl = ref('')

/** Vite 下只有 public/ 内资源会原样提供到根路径，请使用 public/static/login_bg.png */
const publicBase = import.meta.env.BASE_URL

const highlights = [
  { icon: Lock, text: '接口与敏感数据侧：RSA-2048、AES、HMAC-SHA256 等组合，防伪造与防重放' },
  { icon: Key, text: '卡密全生命周期：批量生成、发放、激活、冻结/吊销与状态追踪' },
  { icon: Setting, text: '多应用 AppID / App Secret 分租户隔离与授权' },
  { icon: Monitor, text: '设备侧上报、绑定，异常可观测' },
  { icon: View, text: '激活/验证/管理端操作可审计、可追溯' },
  { icon: Link, text: '官方 Python / JavaScript SDK，可 Docker 部署' }
]

const pageStyle = computed(() => {
  const isDark = themeStore.isDark
  if (loginBgUrl.value) {
    // 提亮度：减暗、必要时加轻暖色漂层，让插画更清晰
    const lift = 'linear-gradient(180deg, rgba(255,247,237,0.12) 0%, rgba(255,255,255,0) 40%)'
    const veil = isDark
      ? `linear-gradient(120deg, rgba(15,23,42,0.42) 0%, rgba(15,23,42,0.22) 50%, rgba(15,23,42,0.5) 100%)`
      : `linear-gradient(120deg, rgba(255,255,255,0.52) 0%, rgba(255,255,255,0.28) 50%, rgba(255,255,255,0.5) 100%)`
    return {
      backgroundImage: `${lift}, ${veil}, url(${loginBgUrl.value})`,
      backgroundSize: 'cover, cover, cover',
      backgroundPosition: 'center',
      backgroundRepeat: 'no-repeat',
      backgroundColor: isDark ? '#0f172a' : '#f1f5f9'
    }
  }
  return isDark
    ? {
        background: 'linear-gradient(165deg, #1c1917 0%, #0f172a 50%, #1e293b 100%)',
        backgroundColor: '#0f172a'
      }
    : {
        background: 'linear-gradient(165deg, #fff7ed 0%, #f8fafc 45%, #e2e8f0 100%)',
        backgroundColor: '#f8fafc'
      }
})

onMounted(() => {
  // 登录页面强制使用浅色主题
  previousThemeState = themeStore.isDark
  themeStore.setDark(false)
  
  const exts = ['png', 'jpg', 'jpeg', 'webp']
  let i = 0
  const tryLoad = () => {
    if (i >= exts.length) return
    const u = `${publicBase}static/login_bg.${exts[i]}`
    const img = new Image()
    img.onload = () => {
      loginBgUrl.value = u
    }
    img.onerror = () => {
      i += 1
      tryLoad()
    }
    img.src = u
  }
  tryLoad()

  const user = localStorage.getItem(R_KEY)
  if (user && localStorage.getItem(R_FLAG) === '1') {
    loginForm.username = user
    rememberMe.value = true
  } else {
    rememberMe.value = false
  }
})

// 组件卸载时恢复主题
onUnmounted(() => {
  if (previousThemeState !== null) {
    themeStore.setDark(previousThemeState)
  }
})

const loginForm = reactive({
  username: '',
  password: ''
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能小于6位', trigger: 'blur' }
  ]
}

function persistRemember() {
  if (rememberMe.value) {
    localStorage.setItem(R_KEY, loginForm.username)
    localStorage.setItem(R_FLAG, '1')
  } else {
    localStorage.removeItem(R_KEY)
    localStorage.setItem(R_FLAG, '0')
  }
}

watch(rememberMe, (v) => {
  if (!v) {
    localStorage.setItem(R_FLAG, '0')
  }
})

const handleLogin = async () => {
  if (!loginFormRef.value) return
  await loginFormRef.value.validate(async (valid) => {
    if (!valid) return
    loading.value = true
    try {
      await userStore.userLogin(loginForm)
      persistRemember()
      ElMessage.success('登录成功')
      router.push('/')
    } catch (e) {
      console.error('登录失败:', e)
    } finally {
      loading.value = false
    }
  })
}

const onForgot = () => {
  ElMessage.info('请联系系统管理员重置密码')
}
</script>

<style scoped>
.login-page {
  position: relative;
  min-height: 100vh;
  display: grid;
  grid-template-columns: minmax(0, 3fr) minmax(300px, 2fr);
  align-items: stretch;
}

/* 深色主题 + 背景图：左栏亮字 */
html.dark .login-page--photo .login-brand__name,
html.dark .login-page--photo .login-intro,
html.dark .login-page--photo .login-highlights li span {
  color: rgba(248, 250, 252, 0.98);
}

html.dark .login-page--photo .login-brand__sub {
  color: #fb923c;
  opacity: 0.95;
}

html.dark .login-page--photo .login-intro {
  text-shadow: 0 1px 3px rgba(0, 0, 0, 0.35);
}

html.dark .login-page--photo .login-highlights li {
  background: rgba(0, 0, 0, 0.16);
  border: 1px solid rgba(255, 255, 255, 0.12);
  color: rgba(248, 250, 252, 0.95);
  backdrop-filter: blur(6px);
}

html.dark .login-page--photo .login-highlights__icon {
  color: #fb923c;
}

/* 浅色主题 + 背景图：高亮层已偏亮，左栏用深字更易读 */
html:not(.dark) .login-page--photo .login-brand__name,
html:not(.dark) .login-page--photo .login-intro,
html:not(.dark) .login-page--photo .login-highlights li span {
  color: #0f172a;
  text-shadow: 0 1px 0 rgba(255, 255, 255, 0.4);
}

html:not(.dark) .login-page--photo .login-brand__sub {
  color: #c2410c;
  font-weight: 600;
}

html:not(.dark) .login-page--photo .login-intro {
  text-shadow: none;
  color: #334155;
  font-size: 13.5px;
}

html:not(.dark) .login-page--photo .login-highlights li {
  background: rgba(255, 255, 255, 0.58);
  border: 1px solid rgba(255, 255, 255, 0.75);
  color: #1e293b;
  backdrop-filter: blur(8px);
}

html:not(.dark) .login-page--photo .login-highlights__icon {
  color: #ea580c;
}

.login-theme-fab {
  position: fixed;
  top: 16px;
  right: 16px;
  z-index: 20;
  color: #f97316 !important;
  background: rgba(15, 23, 42, 0.65) !important;
  border: 1px solid rgba(255, 255, 255, 0.12) !important;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}

html:not(.dark) .login-theme-fab {
  background: rgba(255, 255, 255, 0.9) !important;
  color: #ea580c !important;
  border-color: rgba(0, 0, 0, 0.08) !important;
}

/* 左栏 */
.login-left {
  position: relative;
  padding: clamp(24px, 4vw, 48px);
  display: flex;
  align-items: center;
  overflow: hidden;
  background: rgba(0, 0, 0, 0.06);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
}

html:not(.dark) .login-page--photo .login-left {
  background: rgba(255, 255, 255, 0.18);
  border-right: 1px solid rgba(255, 255, 255, 0.35);
}

.login-left__inner {
  position: relative;
  z-index: 1;
  max-width: 520px;
  width: 100%;
  margin: 0 auto;
  padding: clamp(8px, 1.5vh, 16px) 0;
}

html:not(.dark) .login-page:not(.login-page--photo) .login-left {
  background: linear-gradient(145deg, #fff7ed 0%, #ffedd5 100%);
}
html:not(.dark) .login-page:not(.login-page--photo) .login-brand__name {
  color: #1f2937;
}
html:not(.dark) .login-page:not(.login-page--photo) .login-intro {
  color: #4b5563;
  text-shadow: none;
}
html:not(.dark) .login-page:not(.login-page--photo) .login-highlights li {
  background: rgba(255, 255, 255, 0.5);
  border: 1px solid rgba(249, 115, 22, 0.12);
  color: #1f2937;
}
html:not(.dark) .login-page:not(.login-page--photo) .login-highlights__icon {
  color: #f97316;
}

.login-brand {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
}

.login-brand__logo {
  border-radius: 16px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2);
  flex-shrink: 0;
}

.login-brand__name {
  font-size: clamp(22px, 2.2vw, 30px);
  font-weight: 700;
  color: #f8fafc;
  letter-spacing: 0.06em;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.25);
}

.login-brand__sub {
  color: #fb923c;
  font-size: 14px;
  margin-top: 4px;
  font-weight: 500;
}

.login-intro {
  line-height: 1.8;
  color: rgba(226, 232, 240, 0.92);
  font-size: 13.5px;
  margin-bottom: 28px;
  max-width: 52ch;
}

.login-highlights {
  list-style: none;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px 14px;
}

@media (max-width: 1200px) {
  .login-highlights {
    grid-template-columns: 1fr;
  }
}

.login-highlights li {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 10px 12px;
  border-radius: 12px;
  background: rgba(0, 0, 0, 0.18);
  border: 1px solid rgba(255, 255, 255, 0.08);
  font-size: 12px;
  line-height: 1.5;
  transition: transform 0.25s cubic-bezier(0.4, 0, 0.2, 1);
}

.login-highlights li:hover {
  transform: translateY(-1px);
}

.login-highlights__icon {
  color: #f97316;
  flex-shrink: 0;
  margin-top: 1px;
}

/* 右栏：有背景图时不铺死白，让毛玻璃透底 */
.login-right {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 28px 20px 36px;
  position: relative;
  background: rgba(0, 0, 0, 0.04);
}

html:not(.dark) .login-page--photo .login-right {
  background: rgba(255, 255, 255, 0.06);
}

html:not(.dark) .login-page:not(.login-page--photo) .login-right {
  background: #e8eef5;
}

.login-glass {
  width: 100%;
  max-width: 400px;
  padding: 32px 28px 36px;
  border-radius: 18px;
  background: rgba(15, 23, 42, 0.25);
  border: 1px solid rgba(255, 255, 255, 0.2);
  box-shadow: 0 16px 48px rgba(0, 0, 0, 0.2);
  backdrop-filter: blur(20px) saturate(1.15);
  -webkit-backdrop-filter: blur(20px) saturate(1.15);
  animation: glass-in 0.2s ease-out;
}

html.dark .login-page--photo .login-glass {
  background: rgba(15, 23, 42, 0.3);
  border: 1px solid rgba(255, 255, 255, 0.16);
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.25);
}

/* 浅色主题：磨砂半透明，避免整块实白 */
html:not(.dark) .login-glass {
  background: rgba(255, 255, 255, 0.38);
  border: 1px solid rgba(255, 255, 255, 0.72);
  box-shadow: 0 12px 40px rgba(15, 23, 42, 0.12);
  backdrop-filter: blur(22px) saturate(1.2);
  -webkit-backdrop-filter: blur(22px) saturate(1.2);
}

@keyframes glass-in {
  from {
    opacity: 0.85;
    transform: translateY(8px) scale(0.99);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.login-mascot {
  width: 70px;
  height: 70px;
  margin: 0 auto 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 18px;
  background: linear-gradient(180deg, rgba(255, 247, 237, 0.15), rgba(255, 237, 213, 0.08));
  transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

html:not(.dark) .login-mascot {
  background: linear-gradient(180deg, rgba(255, 247, 237, 0.85), rgba(255, 237, 213, 0.6));
  border: 1px solid rgba(255, 255, 255, 0.6);
  backdrop-filter: blur(6px);
}

html:not(.dark) .login-page--photo .login-mascot {
  background: rgba(255, 255, 255, 0.4);
  border: 1px solid rgba(255, 255, 255, 0.7);
  backdrop-filter: blur(8px);
}

.login-mascot.is-typing {
  transform: scale(1.04) rotate(-2deg);
}

.login-mascot.is-typing img {
  filter: drop-shadow(0 4px 8px rgba(249, 115, 22, 0.4));
}

.login-glass__title {
  text-align: center;
  font-size: 20px;
  font-weight: 700;
  color: var(--el-text-color-primary);
  margin-bottom: 4px;
}

.login-glass__desc {
  text-align: center;
  font-size: 13px;
  color: var(--el-text-color-secondary);
  margin-bottom: 20px;
}

.login-form :deep(.el-form-item__label) {
  font-weight: 600;
}

.login-form__row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: -4px 0 16px;
  font-size: 14px;
}

.login-forgot {
  padding: 0;
}

.login-submit {
  width: 100%;
  height: 44px;
  font-size: 16px;
  font-weight: 600;
  border-radius: 12px;
}

@media (max-width: 900px) {
  .login-page {
    grid-template-columns: 1fr;
  }
  .login-left {
    padding-bottom: 0;
  }
  .login-right {
    padding-top: 0;
  }
}
</style>
