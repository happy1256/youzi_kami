<template>
  <div class="kamis-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>卡密管理</span>
          <el-button type="primary" @click="showGenerateDialog">
            <el-icon><Plus /></el-icon>
            批量生成
          </el-button>
        </div>
      </template>

      <!-- 筛选条件 -->
      <el-form :inline="true" :model="queryParams" class="filter-form">
        <el-form-item label="应用">
          <el-select v-model="queryParams.app_id" placeholder="选择应用" style="width: 200px" @change="handleAppChange">
            <el-option
              v-for="app in apps"
              :key="app.app_id"
              :label="app.name"
              :value="app.app_id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="queryParams.status" placeholder="全部" clearable style="width: 120px" @change="loadKamis">
            <el-option label="未使用" value="unused" />
            <el-option label="已激活" value="active" />
            <el-option label="已冻结" value="frozen" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadKamis">查询</el-button>
        </el-form-item>
      </el-form>

      <!-- 当前应用 AppID / App Secret 快捷复制 -->
      <div v-if="currentApp" class="app-cred-bar">
        <div class="app-cred-bar__row">
          <span class="app-cred-bar__label">App ID</span>
          <code class="app-cred-bar__val">{{ currentApp.app_id }}</code>
          <el-button class="kami-copy-btn" size="small" :icon="DocumentCopy" @click="copyToClipboard(currentApp.app_id)">
            复制
          </el-button>
        </div>
        <div class="app-cred-bar__row">
          <span class="app-cred-bar__label">App Secret</span>
          <code class="app-cred-bar__val app-cred-bar__val--secret">••••••••••••••••</code>
          <el-button class="kami-copy-btn" size="small" :icon="DocumentCopy" @click="copyToClipboard(currentApp.app_secret)">
            复制
          </el-button>
        </div>
        <div class="app-cred-bar__row">
          <el-button type="success" size="small" @click="openTestScene">
            <el-icon><VideoPlay /></el-icon>
            测试场景
          </el-button>
        </div>
      </div>

      <!-- 提示：未选择应用 -->
      <el-empty v-if="!queryParams.app_id" description="请先选择应用" />

      <!-- 卡密表格 -->
      <el-table
        v-else
        :data="kamis"
        v-loading="loading"
        element-loading-custom-class="yz-bounce"
        border
        stripe
      >
        <el-table-column prop="kami_code" label="卡密" min-width="220">
          <template #default="{ row }">
            <div class="kami-code-cell">
              <span class="kami-code-text">{{ row.kami_code }}</span>
              <el-button
                class="kami-copy-btn kami-copy-btn--icon"
                :icon="DocumentCopy"
                size="small"
                circle
                @click="copyToClipboard(row.kami_code)"
              />
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="kami_type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag>{{ getTypeText(row.kami_type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="bind_uuid" label="绑定设备" min-width="150" show-overflow-tooltip />
        <el-table-column prop="activate_time" label="激活时间" width="180">
          <template #default="{ row }">
            <span v-if="row.activate_time">{{ formatBeijingTime(row.activate_time) }}</span>
            <span v-else style="color: #999">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="expire_time" label="到期时间" width="180">
          <template #default="{ row }">
            <span v-if="row.expire_time">{{ formatBeijingTime(row.expire_time) }}</span>
            <span v-else style="color: #999">永久</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button
              v-if="row.status !== 'frozen'"
              size="small"
              type="danger"
              @click="handleFreeze(row)"
            >
              冻结
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <el-pagination
        v-model:current-page="queryParams.page"
        v-model:page-size="queryParams.page_size"
        :total="total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadKamis"
        @current-change="loadKamis"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <!-- 批量生成对话框 -->
    <el-dialog v-model="generateDialogVisible" title="批量生成卡密" width="500px">
      <el-form :model="generateForm" label-width="100px">
        <el-form-item label="应用" required>
          <el-select v-model="generateForm.app_id" placeholder="选择应用" style="width: 100%">
            <el-option
              v-for="app in apps"
              :key="app.app_id"
              :label="app.name"
              :value="app.app_id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="卡密类型" required>
          <el-select v-model="generateForm.kami_type" placeholder="选择类型" style="width: 100%">
            <el-option label="天卡" value="day" />
            <el-option label="月卡" value="month" />
            <el-option label="永久" value="lifetime" />
            <el-option label="积分" value="points" />
            <el-option label="次卡" value="times" />
          </el-select>
        </el-form-item>
        <el-form-item v-if="generateForm.kami_type === 'times'" label="次数" required>
          <el-input-number
            v-model="generateForm.times"
            :min="1"
            :max="10000"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="生成数量" required>
          <el-input-number
            v-model="generateForm.count"
            :min="1"
            :max="1000"
            style="width: 100%"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="generateDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleGenerate" :loading="generating">
          生成
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, DocumentCopy, VideoPlay } from '@element-plus/icons-vue'
import { getKamis, batchCreateKamis, freezeKami } from '../api/kami'
import { getApps } from '../api/admin'
import { formatBeijingTime } from '../utils/datetime'
import { useUserStore } from '../stores/user'

const userStore = useUserStore()
const isAdmin = computed(() => userStore.userInfo?.is_admin || false)
const currentUsername = computed(() => userStore.userInfo?.username || '')

const loading = ref(false)
const generating = ref(false)
const kamis = ref([])
const apps = ref([])
const total = ref(0)
const generateDialogVisible = ref(false)

const queryParams = reactive({
  app_id: '',  // 默认为空，显示全部
  status: '',
  page: 1,
  page_size: 20
})

const currentApp = computed(() => apps.value.find((a) => a.app_id === queryParams.app_id) || null)

const generateForm = reactive({
  app_id: '',
  kami_type: 'day',
  times: 1,
  count: 10
})

// 加载应用列表
const loadApps = async () => {
  try {
    const res = await getApps()
    let allApps = res.data
    
    // 非 admin 用户只显示自己创建或被授权的应用
    if (!isAdmin.value) {
      allApps = allApps.filter(app => 
        app.created_by === currentUsername.value || 
        app.authorized_users?.includes(currentUsername.value)
      )
    }
    
    apps.value = allApps
    
    // 如果有应用且当前没有选择，自动选择第一个
    if (apps.value.length > 0 && !queryParams.app_id) {
      queryParams.app_id = apps.value[0].app_id
      generateForm.app_id = apps.value[0].app_id
      // 自动加载卡密
      await loadKamis()
    } else if (apps.value.length > 0) {
      generateForm.app_id = queryParams.app_id
    }
  } catch (error) {
    console.error('加载应用失败:', error)
    ElMessage.error('加载应用列表失败')
  }
}

// 应用切换处理
const handleAppChange = () => {
  // 同步更新生成表单的 app_id
  generateForm.app_id = queryParams.app_id
  loadKamis()
}

// 加载卡密列表
const loadKamis = async () => {
  if (!queryParams.app_id) {
    kamis.value = []
    total.value = 0
    return
  }
  
  loading.value = true
  try {
    const res = await getKamis(queryParams)
    kamis.value = res.data.items
    total.value = res.data.total
  } catch (error) {
    console.error('加载失败:', error)
    ElMessage.error('加载卡密列表失败')
  } finally {
    loading.value = false
  }
}

// 显示生成对话框
const showGenerateDialog = () => {
  generateForm.count = 10
  generateDialogVisible.value = true
}

// 批量生成
const handleGenerate = async () => {
  if (!generateForm.app_id) {
    ElMessage.warning('请选择应用')
    return
  }
  
  if (generateForm.kami_type === 'times' && (!generateForm.times || generateForm.times <= 0)) {
    ElMessage.warning('次卡类型必须指定有效次数')
    return
  }

  generating.value = true
  try {
    const params = {
      app_id: generateForm.app_id,
      kami_type: generateForm.kami_type,
      count: generateForm.count
    }
    
    // 如果是次卡，添加 times 参数
    if (generateForm.kami_type === 'times') {
      params.times = generateForm.times
    }
    
    const res = await batchCreateKamis(params)
    ElMessage.success(`成功生成 ${res.data.count} 个卡密`)
    generateDialogVisible.value = false
    loadKamis()
  } catch (error) {
    console.error('生成失败:', error)
  } finally {
    generating.value = false
  }
}

// 冻结卡密
const handleFreeze = async (row) => {
  try {
    await ElMessageBox.confirm('确定要冻结该卡密吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await freezeKami(row.kami_code)
    ElMessage.success('冻结成功')
    loadKamis()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('冻结失败:', error)
    }
  }
}

// 获取类型文本
const getTypeText = (type) => {
  const map = {
    day: '天卡',
    month: '月卡',
    lifetime: '永久',
    points: '积分',
    times: '次卡'
  }
  return map[type] || type
}

// 获取状态文本
const getStatusText = (status) => {
  const map = {
    unused: '未使用',
    active: '已激活',
    frozen: '已冻结'
  }
  return map[status] || status
}

// 获取状态类型
const getStatusType = (status) => {
  const map = {
    unused: 'info',
    active: 'success',
    frozen: 'danger'
  }
  return map[status] || ''
}

// 复制到剪贴板
const copyToClipboard = async (text) => {
  try {
    // 优先使用现代 Clipboard API
    if (navigator.clipboard && navigator.clipboard.writeText) {
      await navigator.clipboard.writeText(text)
      ElMessage.success('复制成功')
      return
    }
  } catch (error) {
    console.warn('Clipboard API failed:', error)
  }
  
  // 降级方案：使用传统方法
  try {
    const textarea = document.createElement('textarea')
    textarea.value = text
    textarea.style.position = 'fixed'
    textarea.style.left = '-9999px'
    textarea.style.top = '-9999px'
    textarea.style.opacity = '0'
    document.body.appendChild(textarea)
    textarea.focus()
    textarea.select()
    
    const successful = document.execCommand('copy')
    document.body.removeChild(textarea)
    
    if (successful) {
      ElMessage.success('复制成功')
    } else {
      ElMessage.error('复制失败，请手动复制')
    }
  } catch (err) {
    console.error('Copy failed:', err)
    ElMessage.error('复制失败，请手动复制')
  }
}

// 打开测试场景
const openTestScene = () => {
  if (!queryParams.app_id) {
    ElMessage.warning('请先选择应用')
    return
  }
  
  // 获取当前域名和端口
  const baseUrl = window.location.origin
  // 构建测试页面URL，传递app_id参数
  const testUrl = `${baseUrl}/sdk/js_example.html?app_id=${queryParams.app_id}`
  window.open(testUrl, '_blank')
}

onMounted(() => {
  loadApps()
  loadKamis()
})
</script>

<style scoped>
.kamis-container {
  height: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.filter-form {
  margin-bottom: 16px;
}

/* 高对比复制按钮：暖橙描边 + 主色图标，比 link 主色更易辨认 */
.kami-copy-btn {
  --el-button-text-color: #c2410c;
  --el-button-bg-color: rgba(255, 247, 237, 0.95);
  --el-button-border-color: rgba(234, 88, 12, 0.45);
  --el-button-hover-text-color: #9a3412;
  --el-button-hover-bg-color: rgba(255, 237, 213, 0.95);
  --el-button-hover-border-color: #ea580c;
  font-weight: 600;
}
html.dark .kami-copy-btn {
  --el-button-text-color: #fdba74;
  --el-button-bg-color: rgba(30, 41, 59, 0.9);
  --el-button-border-color: rgba(251, 146, 60, 0.5);
  --el-button-hover-text-color: #ffedd5;
  --el-button-hover-bg-color: rgba(51, 65, 85, 0.95);
  --el-button-hover-border-color: #fb923c;
}

.kami-copy-btn--icon {
  min-width: 32px;
  padding: 6px;
  font-size: 16px;
}

.kami-code-cell {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.kami-code-text {
  word-break: break-all;
  font-family: ui-monospace, monospace;
  font-size: 13px;
}

.app-cred-bar {
  margin: 0 0 18px;
  padding: 12px 16px;
  border-radius: 12px;
  background: linear-gradient(135deg, rgba(255, 247, 237, 0.65) 0%, rgba(255, 255, 255, 0.75) 100%);
  border: 1px solid rgba(234, 88, 12, 0.2);
  display: flex;
  flex-direction: column;
  gap: 10px;
}
html.dark .app-cred-bar {
  background: linear-gradient(135deg, rgba(30, 27, 23, 0.6) 0%, rgba(30, 41, 59, 0.5) 100%);
  border-color: rgba(251, 146, 60, 0.2);
}
.app-cred-bar__row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
  font-size: 13px;
}
.app-cred-bar__label {
  flex: 0 0 auto;
  min-width: 5.5em;
  color: var(--el-text-color-secondary);
  font-weight: 600;
}
.app-cred-bar__val {
  flex: 1 1 200px;
  min-width: 0;
  padding: 4px 8px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.8);
  border: 1px solid rgba(15, 23, 42, 0.08);
  font-family: ui-monospace, monospace;
  font-size: 12px;
  color: #0f172a;
  word-break: break-all;
}
html.dark .app-cred-bar__val {
  background: rgba(15, 23, 42, 0.5);
  border-color: rgba(255, 255, 255, 0.1);
  color: #e2e8f0;
}
.app-cred-bar__val--secret {
  color: #b45309;
}
html.dark .app-cred-bar__val--secret {
  color: #fbbf24;
}
</style>
