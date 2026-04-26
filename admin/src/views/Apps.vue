<template>
  <div class="apps-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>应用列表</span>
          <el-button type="primary" @click="showCreateDialog">
            <el-icon><Plus /></el-icon>
            创建应用
          </el-button>
        </div>
      </template>

      <el-table
        :data="apps"
        v-loading="loading"
        element-loading-custom-class="yz-bounce"
        border
        stripe
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="app_id" label="App ID" min-width="200" />
        <el-table-column prop="name" label="应用名称" min-width="150" />
        <el-table-column prop="app_secret" label="App Secret" min-width="200">
          <template #default="{ row }">
            <el-text type="danger" copyable>{{ row.app_secret }}</el-text>
          </template>
        </el-table-column>
        <el-table-column prop="created_by" label="创建人" width="120" />
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatBeijingTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'">
              {{ row.status === 1 ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="460" fixed="right">
          <template #default="{ row }">
            <el-button
              size="small"
              :type="row.status === 1 ? 'warning' : 'success'"
              @click="toggleStatus(row)"
            >
              {{ row.status === 1 ? '禁用' : '启用' }}
            </el-button>
            <el-button size="small" type="primary" @click="showAuthorizeDialog(row)">
              授权
            </el-button>
            <el-button size="small" type="info" @click="viewDetail(row)">
              详情
            </el-button>
            <el-button size="small" type="success" @click="openTestScene(row)">
              测试场景
            </el-button>
            <el-button size="small" type="danger" @click="handleDelete(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 创建应用对话框 -->
    <el-dialog
      v-model="createDialogVisible"
      title="创建应用"
      width="500px"
    >
      <el-form :model="createForm" label-width="100px">
        <el-form-item label="应用名称" required>
          <el-input v-model="createForm.name" placeholder="请输入应用名称" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCreate" :loading="creating">
          确定
        </el-button>
      </template>
    </el-dialog>

    <!-- 详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="应用详情"
      width="700px"
    >
      <el-descriptions :column="1" border v-if="currentApp">
        <el-descriptions-item label="App ID">
          {{ currentApp.app_id }}
        </el-descriptions-item>
        <el-descriptions-item label="应用名称">
          {{ currentApp.name }}
        </el-descriptions-item>
        <el-descriptions-item label="App Secret">
          <el-text type="danger" copyable>{{ currentApp.app_secret }}</el-text>
        </el-descriptions-item>
        <el-descriptions-item label="创建人">
          {{ currentApp.created_by || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="创建时间">
          {{ formatBeijingTime(currentApp.created_at) }}
        </el-descriptions-item>
        <el-descriptions-item label="RSA 公钥">
          <el-input
            v-model="currentApp.rsa_public_key"
            type="textarea"
            :rows="6"
            readonly
          />
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>

    <!-- 授权管理对话框 -->
    <el-dialog
      v-model="authorizeDialogVisible"
      title="授权管理"
      width="600px"
    >
      <div v-if="currentApp">
        <el-alert
          :title="`应用：${currentApp.name}`"
          type="info"
          :closable="false"
          style="margin-bottom: 16px"
        />

        <!-- 添加授权 -->
        <el-form :inline="true" class="authorize-form">
          <el-form-item label="用户">
            <el-select v-model="authorizeForm.username" placeholder="选择用户" style="width: 200px" filterable>
              <el-option
                v-for="user in availableUsers"
                :key="user.username"
                :label="`${user.username} (${user.email || '无邮箱'})`"
                :value="user.username"
              />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleAuthorize" :loading="authorizing">
              添加授权
            </el-button>
          </el-form-item>
        </el-form>

        <!-- 授权列表 -->
        <el-divider>已授权用户</el-divider>
        <el-table
          :data="authorizations"
          v-loading="loadingAuth"
          element-loading-custom-class="yz-bounce"
          border
          stripe
          max-height="300"
        >
          <el-table-column prop="username" label="用户名" />
          <el-table-column prop="granted_by" label="授权人" />
          <el-table-column prop="created_at" label="授权时间" width="180">
            <template #default="{ row }">
              {{ formatBeijingTime(row.created_at) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="100">
            <template #default="{ row }">
              <el-button
                size="small"
                type="danger"
                @click="handleRevoke(row.username)"
              >
                取消
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { getApps, createApp, updateAppStatus, deleteApp, authorizeUser, revokeAuthorization, listAuthorizations, getAvailableUsers } from '../api/admin'
import { formatBeijingTime } from '../utils/datetime'

const loading = ref(false)
const creating = ref(false)
const authorizing = ref(false)
const loadingAuth = ref(false)
const apps = ref([])
const authorizations = ref([])
const availableUsers = ref([])
const createDialogVisible = ref(false)
const detailDialogVisible = ref(false)
const authorizeDialogVisible = ref(false)
const currentApp = ref(null)

const createForm = reactive({
  name: ''
})

const authorizeForm = reactive({
  username: ''
})

// 加载应用列表
const loadApps = async () => {
  loading.value = true
  try {
    const res = await getApps()
    apps.value = res.data
  } catch (error) {
    console.error('加载失败:', error)
  } finally {
    loading.value = false
  }
}

// 显示创建对话框
const showCreateDialog = () => {
  createForm.name = ''
  createDialogVisible.value = true
}

// 创建应用
const handleCreate = async () => {
  if (!createForm.name) {
    ElMessage.warning('请输入应用名称')
    return
  }

  creating.value = true
  try {
    await createApp({ name: createForm.name })
    ElMessage.success('创建成功')
    createDialogVisible.value = false
    loadApps()
  } catch (error) {
    console.error('创建失败:', error)
  } finally {
    creating.value = false
  }
}

// 切换状态
const toggleStatus = async (row) => {
  const newStatus = row.status === 1 ? 0 : 1
  const action = newStatus === 1 ? '启用' : '禁用'
  
  try {
    await ElMessageBox.confirm(`确定要${action}该应用吗？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await updateAppStatus(row.app_id, newStatus)
    ElMessage.success(`${action}成功`)
    loadApps()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('操作失败:', error)
    }
  }
}

// 删除应用
const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除应用 "${row.name}" 吗？\n此操作将同时删除该应用下的所有卡密和设备记录，且不可恢复！`,
      '警告',
      {
        confirmButtonText: '确定删除',
        cancelButtonText: '取消',
        type: 'error',
        distinguishCancelAndClose: true
      }
    )
    
    const res = await deleteApp(row.app_id)
    ElMessage.success(res.message || '删除成功')
    loadApps()
  } catch (error) {
    if (error !== 'cancel' && error !== 'close') {
      console.error('删除失败:', error)
      ElMessage.error('删除失败')
    }
  }
}

// 查看详情
const viewDetail = (row) => {
  currentApp.value = row
  detailDialogVisible.value = true
}

// 打开测试场景
const openTestScene = (row) => {
  // 获取当前域名和端口
  const baseUrl = window.location.origin
  // 构建测试页面URL，传递app_id参数
  // 测试页面位于 public/sdk/js_sdk/ 目录下
  const testUrl = `${baseUrl}/sdk/js_example.html?app_id=${row.app_id}`
  window.open(testUrl, '_blank')
}

// 显示授权对话框
const showAuthorizeDialog = async (row) => {
  currentApp.value = row
  authorizeDialogVisible.value = true
  authorizeForm.username = ''
  await loadAuthorizations(row.app_id)
  await loadAvailableUsers()
}

// 加载可授权的用户列表
const loadAvailableUsers = async () => {
  try {
    const res = await getAvailableUsers()
    availableUsers.value = res.data
  } catch (error) {
    console.error('加载用户列表失败:', error)
  }
}

// 加载授权列表
const loadAuthorizations = async (appId) => {
  loadingAuth.value = true
  try {
    const res = await listAuthorizations(appId)
    authorizations.value = res.data
  } catch (error) {
    console.error('加载授权列表失败:', error)
    ElMessage.error('加载授权列表失败')
  } finally {
    loadingAuth.value = false
  }
}

// 添加授权
const handleAuthorize = async () => {
  if (!authorizeForm.username) {
    ElMessage.warning('请输入用户名')
    return
  }

  authorizing.value = true
  try {
    await authorizeUser(currentApp.value.app_id, authorizeForm.username)
    ElMessage.success('授权成功')
    authorizeForm.username = ''
    await loadAuthorizations(currentApp.value.app_id)
  } catch (error) {
    console.error('授权失败:', error)
    // 错误信息已经在 API 层处理
  } finally {
    authorizing.value = false
  }
}

// 取消授权
const handleRevoke = async (username) => {
  try {
    await ElMessageBox.confirm(`确定要取消用户 "${username}" 的授权吗？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await revokeAuthorization(currentApp.value.app_id, username)
    ElMessage.success('已取消授权')
    await loadAuthorizations(currentApp.value.app_id)
  } catch (error) {
    if (error !== 'cancel') {
      console.error('取消授权失败:', error)
    }
  }
}

onMounted(() => {
  loadApps()
})
</script>

<style scoped>
.apps-container {
  height: 100%;
  animation: fadeIn 0.5s ease-in;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

:deep(.el-table th) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  font-weight: 600;
}

:deep(.el-tag) {
  border-radius: 12px;
  padding: 4px 12px;
}

.authorize-form {
  margin-bottom: 16px;
}
</style>
