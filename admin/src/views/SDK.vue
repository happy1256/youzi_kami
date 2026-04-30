<template>
  <div class="sdk-container">
    <el-card class="header-card">
      <div class="header-content">
        <h1 class="title">🚀 立即接入</h1>
        <p class="subtitle">提供 Python、JavaScript、Java 三种语言的 SDK，快速集成卡密验证功能</p>
      </div>
    </el-card>

    <!-- SDK 特性展示 -->
    <el-row :gutter="20" class="features-row">
      <el-col :span="8">
        <el-card class="feature-card" shadow="hover">
          <div class="feature-icon python">🐍</div>
          <h3>Python SDK</h3>
          <ul class="feature-list">
            <li>✅ 支持 Windows/macOS/Linux</li>
            <li>✅ 自动设备指纹生成</li>
            <li>✅ RSA + AES 混合加密</li>
            <li>✅ 简单易用，5 行代码接入</li>
          </ul>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card class="feature-card" shadow="hover">
          <div class="feature-icon javascript">🌐</div>
          <h3>JavaScript SDK</h3>
          <ul class="feature-list">
            <li>✅ 浏览器原生支持</li>
            <li>✅ Canvas/WebGL 设备指纹</li>
            <li>✅ 防篡改签名验证</li>
            <li>✅ Vue/React 完美集成</li>
          </ul>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card class="feature-card" shadow="hover">
          <div class="feature-icon java">☕</div>
          <h3>Java SDK</h3>
          <ul class="feature-list">
            <li>✅ Java 8+ 兼容</li>
            <li>✅ Maven/Gradle 支持</li>
            <li>✅ 线程安全设计</li>
            <li>✅ Spring Boot 无缝集成</li>
          </ul>
        </el-card>
      </el-col>
    </el-row>

    <!-- SDK 文档和下载 -->
    <el-tabs v-model="activeTab" type="border-card" class="sdk-tabs">
      <!-- Python SDK -->
      <el-tab-pane label="Python SDK" name="python">
        <div class="sdk-content">
          <div class="sdk-header">
            <h2>🐍 Python SDK</h2>
            <el-button type="primary" size="large" @click="downloadSDK('python')">
              <el-icon><Download /></el-icon>
              下载 SDK
            </el-button>
          </div>
          
          <el-divider />
          
          <h3>📦 文件结构</h3>
          <el-alert type="info" :closable="false" style="margin-bottom: 15px" class="file-structure-alert">
            <pre style="margin: 0; font-family: monospace; color: #303133; font-weight: 500;">youzi-kami-python-sdk-1.0.0/
├── youzi_kami.py          # SDK 核心文件
├── README.md              # 使用文档
├── requirements.txt       # 依赖清单
├── python_example.py      # 使用示例
└── setup.py               # 安装配置</pre>
          </el-alert>

          <h3>🚀 快速开始</h3>
          <h4>1. 下载并解压 SDK</h4>
          <el-alert type="warning" :closable="false" style="margin-bottom: 15px" class="tip-alert">
            <span style="color: #303133; font-weight: 500;">点击上方「下载 SDK」按钮，解压到您的项目目录</span>
          </el-alert>

          <h4>2. 安装依赖</h4>
          <CodeHighlight language="bash" :code="pythonCode.install" />

          <h4>3. 初始化 SDK</h4>
          <CodeHighlight language="python" :code="pythonCode.init" />

          <h4>4. 验证卡密</h4>
          <CodeHighlight language="python" :code="pythonCode.verify" />

          <h4>5. 上报事件</h4>
          <CodeHighlight language="python" :code="pythonCode.report" />

          <h4>6. 心跳保持</h4>
          <CodeHighlight language="python" :code="pythonCode.heartbeat" />
        </div>
      </el-tab-pane>

      <!-- JavaScript SDK -->
      <el-tab-pane label="JavaScript SDK" name="javascript">
        <div class="sdk-content">
          <div class="sdk-header">
            <h2>🌐 JavaScript SDK</h2>
            <el-button type="primary" size="large" @click="downloadSDK('javascript')">
              <el-icon><Download /></el-icon>
              下载 SDK
            </el-button>
          </div>
          
          <el-divider />
          
          <h3>📦 文件结构</h3>
          <el-alert type="info" :closable="false" style="margin-bottom: 15px" class="file-structure-alert">
            <pre style="margin: 0; font-family: monospace; color: #303133; font-weight: 500;">youzi-kami-js-sdk-1.0.0/
├── youzi-kami.js              # 🔒 混淆版本（生产环境）
├── youzi-kami-complete.js     # ✅ 未混淆版本（推荐开发使用）
├── 1.js                       # 🛡️ 反调试脚本（可选）
├── js_example.html            # 完整示例页面
├── package.json               # NPM 包配置
└── README.md                  # 详细文档</pre>
          </el-alert>

          <h3>🚀 快速开始</h3>
          <h4>1. 下载并解压 SDK</h4>
          <el-alert type="warning" :closable="false" style="margin-bottom: 15px" class="tip-alert">
            <span style="color: #303133; font-weight: 500;">点击上方「下载 SDK」按钮，解压到您的项目目录</span>
          </el-alert>

          <h4>2. 引入依赖</h4>
          <el-alert type="info" :closable="false" style="margin-bottom: 15px" class="tip-alert">
            <pre style="margin: 0; color: #303133; font-weight: 500;">&lt;!-- 引入加密库 --&gt;
&lt;script src="https://cdnjs.cloudflare.com/ajax/libs/crypto-js/4.1.1/crypto-js.min.js"&gt;&lt;/script&gt;
&lt;script src="https://cdnjs.cloudflare.com/ajax/libs/jsencrypt/3.3.2/jsencrypt.min.js"&gt;&lt;/script&gt;

&lt;!-- 引入 SDK（开发环境使用完整版，生产环境使用混淆版）--&gt;
&lt;script src="youzi-kami-complete.js"&gt;&lt;/script&gt;</pre>
          </el-alert>

          <h4>3. 初始化 SDK</h4>
          <CodeHighlight language="javascript" :code="jsCode.init" />

          <h4>4. 验证卡密</h4>
          <CodeHighlight language="javascript" :code="jsCode.verify" />

          <h4>5. 上报事件</h4>
          <CodeHighlight language="javascript" :code="jsCode.report" />

          <h4>6. 心跳保持</h4>
          <CodeHighlight language="javascript" :code="jsCode.heartbeat" />
        </div>
      </el-tab-pane>

      <!-- Java SDK -->
      <el-tab-pane label="Java SDK" name="java">
        <div class="sdk-content">
          <div class="sdk-header">
            <h2>☕ Java SDK</h2>
            <el-button type="primary" size="large" @click="downloadSDK('java')">
              <el-icon><Download /></el-icon>
              下载 SDK
            </el-button>
          </div>
          
          <el-divider />
          
          <h3>📦 文件结构</h3>
          <el-alert type="info" :closable="false" style="margin-bottom: 15px" class="file-structure-alert">
            <pre style="margin: 0; font-family: monospace; color: #303133; font-weight: 500;">youzi-kami-java-sdk-1.0.0/
├── YouziKamiSDK.java          # SDK 核心类
├── Example.java               # 完整使用示例
├── pom.xml                    # Maven 配置
├── README.md                  # 详细文档
└── src/                       # 源代码目录
    └── main/
        └── java/
            └── com/youzi/kami/</pre>
          </el-alert>

          <h3>🚀 快速开始</h3>
          <h4>1. 下载并解压 SDK</h4>
          <el-alert type="warning" :closable="false" style="margin-bottom: 15px" class="tip-alert">
            <span style="color: #303133; font-weight: 500;">点击上方「下载 SDK」按钮，解压到您的项目目录</span>
          </el-alert>

          <h4>2. 导入项目</h4>
          <el-alert type="info" :closable="false" style="margin-bottom: 15px" class="tip-alert">
            <pre style="margin: 0; color: #303133; font-weight: 500;">方式一：Maven 本地安装
cd youzi-kami-java-sdk-1.0.0
mvn clean install

方式二：直接复制源码
将 src/main/java/com/youzi/kami 目录复制到您的项目中</pre>
          </el-alert>

          <h4>3. 初始化 SDK</h4>
          <CodeHighlight language="java" :code="javaCode.init" />

          <h4>4. 验证卡密</h4>
          <CodeHighlight language="java" :code="javaCode.verify" />

          <h4>5. 上报事件</h4>
          <CodeHighlight language="java" :code="javaCode.report" />

          <h4>6. 心跳保持</h4>
          <CodeHighlight language="java" :code="javaCode.heartbeat" />
        </div>
      </el-tab-pane>
    </el-tabs>

    <!-- 联系作者 -->
    <el-card class="contact-card">
      <h3>💬 需要帮助？</h3>
      <p>如有任何问题或需要获取测试账号，请联系作者：</p>
      <div class="contact-info">
        <div class="contact-item">
          <el-icon :size="24"><ChatDotRound /></el-icon>
          <span>微信：<strong>d18880848565</strong></span>
        </div>
        <div class="contact-item">
          <el-icon :size="24"><VideoCamera /></el-icon>
          <span>抖音：<strong>柚子spider</strong></span>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Download, ChatDotRound, VideoCamera } from '@element-plus/icons-vue'
import CodeHighlight from '../components/CodeHighlight.vue'

const activeTab = ref('python')

// Python 代码示例
const pythonCode = {
  install: `# 进入解压后的 SDK 目录
cd youzi-kami-python-sdk-1.0.0

# 安装依赖
pip install -r requirements.txt

# 或者安装 SDK 到 Python 环境
pip install .`,
  
  init: `from youzi_kami import YouziKamiSDK

# 初始化 SDK
sdk = YouziKamiSDK(
    app_id='your_app_id',
    app_secret='your_app_secret',
    server_url='http://localhost:8000'
)`,
  
  verify: `# 验证卡密
result = sdk.verify('KAMI_CODE_123')

if result['success']:
    print(f"✅ 验证成功！")
    print(f"卡密类型: {result['kami_type']}")
    print(f"到期时间: {result.get('expire_time', '永久')}")
else:
    print(f"❌ 验证失败: {result['message']}")`,
  
  report: `# 上报事件
result = sdk.report_event(
    kami_code='KAMI_CODE_123',
    event_type='login',
    extra_data={'username': 'test_user'}
)

if result['success']:
    print("✅ 事件上报成功")`,
  
  heartbeat: `# 心跳保持（每30秒）
import time

while True:
    result = sdk.heartbeat('KAMI_CODE_123')
    if result['success']:
        print("💓 心跳成功")
    time.sleep(30)`
}

// JavaScript 代码示例
const jsCode = {
  init: `// 初始化 SDK
const sdk = new YouziKamiSDK({
    appId: 'your_app_id',
    appSecret: 'your_app_secret',
    serverUrl: 'http://localhost:8000'
});

// 等待公钥加载
await new Promise(resolve => setTimeout(resolve, 1500));`,
  
  verify: `// 验证卡密
const result = await sdk.verify('KAMI_CODE_123');

if (result.success) {
    console.log('✅ 验证成功！');
    console.log('卡密类型:', result.kami_type);
    console.log('到期时间:', result.expire_time || '永久');
} else {
    console.log('❌ 验证失败:', result.message);
}`,
  
  report: `// 上报事件
const result = await sdk.reportEvent('KAMI_CODE_123', 'login', {
    username: 'test_user',
    timestamp: new Date().toISOString()
});

if (result.success) {
    console.log('✅ 事件上报成功');
}`,
  
  heartbeat: `// 心跳保持（每30秒）
setInterval(async () => {
    const result = await sdk.heartbeat('KAMI_CODE_123');
    if (result.success) {
        console.log('💓 心跳成功');
    }
}, 30000);`
}

// Java 代码示例
const javaCode = {
  init: `import com.youzi.kami.YouziKamiSDK;

// 初始化 SDK
YouziKamiSDK sdk = new YouziKamiSDK(
    "your_app_id",
    "your_app_secret",
    "http://localhost:8000"
);`,
  
  verify: `// 验证卡密
Map<String, Object> result = sdk.verify("KAMI_CODE_123");

if ((Boolean) result.getOrDefault("success", false)) {
    System.out.println("✅ 验证成功！");
    System.out.println("卡密类型: " + result.get("kami_type"));
    System.out.println("到期时间: " + result.get("expire_time"));
} else {
    System.out.println("❌ 验证失败: " + result.get("message"));
}`,
  
  report: `// 上报事件
Map<String, Object> extraData = new HashMap<>();
extraData.put("username", "test_user");

Map<String, Object> result = sdk.reportEvent(
    "KAMI_CODE_123", 
    "login", 
    extraData
);

if ((Boolean) result.getOrDefault("success", false)) {
    System.out.println("✅ 事件上报成功");
}`,
  
  heartbeat: `// 心跳保持（每30秒）
ScheduledExecutorService scheduler = Executors.newScheduledThreadPool(1);
scheduler.scheduleAtFixedRate(() -> {
    Map<String, Object> result = sdk.heartbeat("KAMI_CODE_123");
    if ((Boolean) result.getOrDefault("success", false)) {
        System.out.println("💓 心跳成功");
    }
}, 0, 30, TimeUnit.SECONDS);`
}

// 下载 SDK
const downloadSDK = async (type) => {
  const downloads = {
    python: '/api/sdk/download?type=python',
    javascript: '/api/sdk/download?type=javascript',
    java: '/api/sdk/download?type=java'
  }
  
  const url = downloads[type]
  if (url) {
    try {
      // 使用 fetch 下载文件
      const response = await fetch(url)
      if (!response.ok) {
        throw new Error('下载失败')
      }
      
      // 获取 blob
      const blob = await response.blob()
      
      // 创建下载链接
      const downloadUrl = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = downloadUrl
      
      // 设置文件名
      const filenames = {
        python: 'youzi-kami-python-sdk-1.0.0.zip',
        javascript: 'youzi-kami-js-sdk-1.0.0.zip',
        java: 'youzi-kami-java-sdk-1.0.0.zip'
      }
      link.download = filenames[type]
      
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      
      // 释放 URL
      window.URL.revokeObjectURL(downloadUrl)
      
      ElMessage.success(`${type.toUpperCase()} SDK 下载已开始`)
    } catch (error) {
      console.error('下载失败:', error)
      ElMessage.error('下载失败，请稍后重试')
    }
  } else {
    ElMessage.error('SDK 文件不存在')
  }
}
</script>

<style scoped>
.sdk-container {
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
}

/* 暗夜模式文字颜色 */
:deep(.dark) .sdk-content h3,
:deep(.dark) .sdk-content h4,
:deep(.dark) .feature-card h3,
:deep(.dark) .feature-list li,
:deep(.dark) .contact-card h3,
:deep(.dark) .contact-card p,
:deep(.dark) .contact-item,
:deep(.dark) .subtitle {
  color: #e5e7eb !important;
}

:deep(.dark) .file-structure-alert pre,
:deep(.dark) .tip-alert span,
:deep(.dark) .tip-alert pre {
  color: #e5e7eb !important;
}

:deep(.dark) .feature-card {
  background-color: #1f2937;
  border-color: #374151;
}

:deep(.dark) .sdk-tabs {
  background-color: #1f2937;
  border-color: #374151;
}

:deep(.dark) .contact-card {
  background: linear-gradient(135deg, #1f2937 0%, #374151 100%);
}

.header-card {
  margin-bottom: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
}

.header-card :deep(.el-card__body) {
  padding: 30px;
}

.header-content {
  text-align: center;
  color: white;
}

.title {
  font-size: 32px;
  margin: 0 0 10px 0;
  font-weight: bold;
}

.subtitle {
  font-size: 16px;
  margin: 0;
  opacity: 0.9;
}

.features-row {
  margin-bottom: 20px;
}

.feature-card {
  height: 100%;
  transition: transform 0.3s;
}

.feature-card:hover {
  transform: translateY(-5px);
}

.feature-icon {
  font-size: 48px;
  text-align: center;
  margin-bottom: 15px;
}

.feature-icon.python {
  color: #3776ab;
}

.feature-icon.javascript {
  color: #f7df1e;
}

.feature-icon.java {
  color: #007396;
}

.feature-card h3 {
  text-align: center;
  margin-bottom: 15px;
  color: #303133;
  font-weight: 600;
}

.feature-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.feature-list li {
  padding: 8px 0;
  color: #303133;
  font-size: 14px;
  font-weight: 400;
}

.sdk-tabs {
  margin-bottom: 20px;
}

.sdk-content {
  padding: 20px;
}

.sdk-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.sdk-header h2 {
  margin: 0;
  font-size: 24px;
}

.sdk-content h3 {
  margin-top: 25px;
  margin-bottom: 15px;
  color: #303133;
  font-size: 18px;
  font-weight: 600;
}

.sdk-content h4 {
  margin-top: 20px;
  margin-bottom: 10px;
  color: #303133;
  font-size: 16px;
  font-weight: 600;
}

/* 文件结构样式 */
.file-structure-alert {
  background: #ecf5ff !important;
  border: 1px solid #b3d8ff !important;
}

.file-structure-alert pre {
  color: #303133 !important;
  font-weight: 500 !important;
}

/* 提示框样式 */
.tip-alert {
  background: #fdf6ec !important;
  border: 1px solid #f5dab1 !important;
}

.tip-alert span,
.tip-alert pre {
  color: #303133 !important;
  font-weight: 500 !important;
}

/* el-alert 中的 code 标签 */
:deep(.el-alert code) {
  background: #f0f2f5;
  padding: 2px 8px;
  border-radius: 4px;
  color: #303133;
  font-weight: 600;
  font-size: 14px;
}

.contact-card {
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  border: none;
}

.contact-card h3 {
  margin-top: 0;
  color: #333;
}

.contact-info {
  display: flex;
  gap: 30px;
  margin-top: 15px;
  flex-wrap: wrap;
}

.contact-item {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 16px;
  color: #555;
}

.contact-item strong {
  color: #667eea;
  font-size: 18px;
}

/* 代码块样式 */
:deep(pre) {
  background: #f5f7fa;
  padding: 15px;
  border-radius: 6px;
  overflow-x: auto;
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 14px;
  line-height: 1.6;
  margin: 10px 0;
  color: #303133;
}

:deep(code) {
  font-family: 'Consolas', 'Monaco', monospace;
  background: #f0f0f0;
  padding: 2px 6px;
  border-radius: 3px;
  font-size: 13px;
  color: #303133;
}

/* el-alert 中的 pre 和 code */
:deep(.el-alert pre),
:deep(.el-alert code) {
  background: transparent;
  padding: 0;
  color: #303133;
  font-weight: 500;
}
</style>
