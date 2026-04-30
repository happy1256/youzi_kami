import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/404',
    name: 'NotFound',
    component: () => import('../views/NotFound.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('../layouts/MainLayout.vue'),
    redirect: '/apps',
    meta: { requiresAuth: true },
    children: [
      {
        path: 'apps',
        name: 'Apps',
        component: () => import('../views/Apps.vue'),
        meta: { title: '应用管理' }
      },
      {
        path: 'kamis',
        name: 'Kamis',
        component: () => import('../views/Kamis.vue'),
        meta: { title: '卡密管理' }
      },
      {
        path: 'devices',
        name: 'Devices',
        component: () => import('../views/Devices.vue'),
        meta: { title: '设备管理' }
      },
      {
        path: 'logs',
        name: 'Logs',
        component: () => import('../views/EventLogs.vue'),
        meta: { title: '事件日志' }
      },
      {
        path: 'users',
        name: 'Users',
        component: () => import('../views/Users.vue'),
        meta: { title: '账号管理' }
      },
      {
        path: 'sdk',
        name: 'SDK',
        component: () => import('../views/SDK.vue'),
        meta: { title: '立即接入' }
      }
    ]
  },
  { path: '/:pathMatch(.*)*', redirect: '/404' }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  
  if (to.meta.requiresAuth && !token) {
    next('/login')
  } else if (to.path === '/login' && token) {
    next('/')
  } else {
    next()
  }
})

export default router
