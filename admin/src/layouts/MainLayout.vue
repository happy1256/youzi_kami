<template>
  <el-container class="layout">
    <el-aside
      :width="collapsed ? '72px' : '228px'"
      :class="['layout__aside', { 'is-collapsed': collapsed }]"
    >
      <div :class="['logo', { 'is-small': collapsed }]">
        <img class="logo__img" :src="`${publicBase}static/brand-logo.svg`" width="40" height="40" alt="" />
        <div v-show="!collapsed" class="logo__text">
          <span class="logo__name">柚子卡密</span>
          <span class="logo__hint">Yuzu</span>
        </div>
      </div>
      <el-menu
        :default-active="activeMenu"
        :collapse="collapsed"
        :collapse-transition="true"
        :router="true"
        :unique-opened="true"
        class="side-menu"
      >
        <el-menu-item index="/apps">
          <el-icon><Setting /></el-icon>
          <span>应用管理</span>
        </el-menu-item>
        <el-menu-item index="/kamis">
          <el-icon><Key /></el-icon>
          <span>卡密管理</span>
        </el-menu-item>
        <el-menu-item index="/devices">
          <el-icon><Monitor /></el-icon>
          <span>设备管理</span>
        </el-menu-item>
        <el-menu-item index="/logs">
          <el-icon><Document /></el-icon>
          <span>事件日志</span>
        </el-menu-item>
        <el-menu-item index="/users">
          <el-icon><UserFilled /></el-icon>
          <span>账号管理</span>
        </el-menu-item>
        <el-menu-item index="/sdk">
          <el-icon><Connection /></el-icon>
          <span>立即接入</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container class="layout__main">
      <el-header class="layout__header" height="64px">
        <div class="layout__header-left">
          <el-button
            :icon="collapsed ? Expand : Fold"
            text
            class="btn-fold"
            :aria-label="collapsed ? '展开' : '收起'"
            @click="collapsed = !collapsed"
          />
          <h4 class="page-title">{{ currentTitle }}</h4>
        </div>
        <div class="layout__header-right">
          <el-button
            class="yz-no-burst"
            :icon="isDark ? Sunny : Moon"
            text
            circle
            :aria-label="isDark ? '切到浅色' : '切到暗色'"
            @click="themeStore.toggle()"
          />
          <el-dropdown trigger="click" @command="handleCommand">
            <span class="user-pill">
              <el-avatar :size="32" class="user-avatar">
                <el-icon><User /></el-icon>
              </el-avatar>
              <span class="user-name">{{ userStore.userInfo?.username || '管理员' }}</span>
              <el-icon class="el-icon--right"><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="logout">
                  <el-icon><SwitchButton /></el-icon>
                  退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <el-main class="main-content">
        <router-view v-slot="{ Component, route: childRoute }">
          <transition name="yz-page-fade" mode="out-in">
            <component :is="Component" :key="childRoute.path" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRoute } from 'vue-router'
import {
  Setting,
  Key,
  Monitor,
  Document,
  User,
  UserFilled,
  ArrowDown,
  SwitchButton,
  Fold,
  Expand,
  Moon,
  Sunny,
  Connection
} from '@element-plus/icons-vue'
import { useUserStore } from '../stores/user'
import { useThemeStore } from '../stores/theme'

const publicBase = import.meta.env.BASE_URL
const route = useRoute()
const userStore = useUserStore()
const themeStore = useThemeStore()

const collapsed = ref(false)
const activeMenu = computed(() => route.path)
const currentTitle = computed(() => route.meta?.title || '')
const isDark = computed(() => themeStore.isDark)

const handleCommand = (command) => {
  if (command === 'logout') {
    userStore.logout()
  }
}
</script>

<style scoped>
.layout {
  height: 100vh;
  max-height: 100vh;
  overflow: hidden;
}

.layout__aside {
  display: flex;
  flex-direction: column;
  background: linear-gradient(180deg, #1e293b 0%, #0f172a 100%);
  border-right: 1px solid rgba(255, 255, 255, 0.06);
  box-shadow: 2px 0 16px rgba(0, 0, 0, 0.12);
  transition: width 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  overflow: hidden;
  flex-shrink: 0;
}

:deep(.side-menu) {
  flex: 1;
  border-right: none;
  --el-menu-bg-color: transparent;
  --el-menu-text-color: #d1d5db;
  --el-menu-active-color: #ffedd5;
  --el-menu-hover-bg-color: rgba(249, 115, 22, 0.2);
  padding: 8px 10px 24px;
}

:deep(.side-menu.el-menu--collapse) {
  padding: 8px 6px;
}

:deep(.side-menu .el-menu-item) {
  border-radius: 10px;
  margin: 4px 0;
  transition: background 0.35s, transform 0.3s, color 0.3s;
  height: 46px;
}

:deep(.side-menu .el-menu-item:hover) {
  background: rgba(249, 115, 22, 0.2) !important;
}

:deep(.side-menu .el-menu-item.is-active) {
  background: linear-gradient(90deg, rgba(249, 115, 22, 0.4), rgba(249, 115, 22, 0.1)) !important;
  color: #fff !important;
  font-weight: 600;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.logo {
  height: 64px;
  min-height: 64px;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 14px 0 12px;
  color: #fff;
  background: linear-gradient(135deg, #ea580c, #c2410c 55%, #9a3412);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  flex-shrink: 0;
}

.logo.is-small {
  justify-content: center;
  padding: 0 6px;
}

.logo__img {
  border-radius: 12px;
  flex-shrink: 0;
  background: #fff1;
}

.logo__text {
  display: flex;
  flex-direction: column;
  min-width: 0;
  overflow: hidden;
}

.logo__name {
  font-size: 17px;
  font-weight: 700;
  line-height: 1.2;
  letter-spacing: 0.04em;
  white-space: nowrap;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.2);
}

.logo__hint {
  font-size: 11px;
  opacity: 0.8;
  margin-top: 2px;
}

.layout__main {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  height: 100%;
}

.layout__header {
  background: var(--el-bg-color, #fff);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 16px 0 8px;
  border-bottom: 1px solid var(--el-border-color-lighter);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  z-index: 2;
  flex-shrink: 0;
}

html.dark .layout__header {
  background: var(--el-bg-color-overlay, #1e293b);
  border-color: #334155;
}

.layout__header-left {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}

.btn-fold {
  font-size: 18px;
  color: var(--el-text-color-regular);
  padding: 8px 10px;
  border-radius: 10px;
  transition: background 0.3s;
}
.btn-fold:hover {
  background: var(--el-fill-color-light, #f3f4f6);
}

html.dark .btn-fold:hover {
  background: #334155;
}

.page-title {
  margin: 0;
  font-size: 17px;
  font-weight: 600;
  color: var(--el-text-color-primary, #1f2937);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.layout__header-right {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.user-pill {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 10px 6px 4px;
  border-radius: 12px;
  cursor: pointer;
  color: var(--el-text-color-primary);
  font-weight: 500;
  font-size: 14px;
  transition: background 0.3s, box-shadow 0.3s;
}
.user-pill:hover {
  background: var(--el-fill-color-light, #f3f4f6);
}
html.dark .user-pill:hover {
  background: #334155;
}

.user-avatar {
  background: linear-gradient(135deg, #f97316, #ea580c) !important;
  color: #fff !important;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.user-name {
  max-width: 120px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.main-content {
  padding: 20px 24px 28px;
  overflow: auto;
  flex: 1;
  min-height: 0;
  /* 浅色：多段柔和渐变，避免发灰发闷；与 theme.css 中 body 同系 */
  background: linear-gradient(
    160deg,
    #e0f2fe 0%,
    #f0f9ff 18%,
    #f8fafc 45%,
    #fff7ed 72%,
    #fffbeb 100%
  );
  background-attachment: local;
}
html.dark .main-content {
  background: linear-gradient(180deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%);
  background-attachment: local;
}

:deep(.main-content .el-button--primary) {
  background: linear-gradient(135deg, #f97316, #ea580c) !important;
  border: none;
}
:deep(.main-content .el-button--primary.is-plain) {
  background: var(--el-color-primary-light-8) !important;
  color: #ea580c;
  border: 1px solid #fdba74;
}
</style>
