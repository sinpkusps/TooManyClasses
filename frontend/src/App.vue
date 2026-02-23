<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import axios from 'axios' // 引入网络请求库

// ================= 1. 状态管理 =================
// 界面设置
const isDark = ref(false)
const isVisible = ref(false)
const currentLang = ref('CN')

// 后端 API 基础地址 (FastAPI 默认是 8000 端口)
const API_BASE = ''

// 用户状态
const isLoggedIn = ref(false)
const username = ref('')

// === 新增：认证弹窗状态 ===
const showAuthModal = ref(false)
const authMode = ref('login') // 'login' 或 'register'
const authForm = ref({ username: '', password: '' })

// 双校区表单数据
const pkuForm = ref({ username: '', password: '', weeks: 16 })
const bjmuForm = ref({ username: '', password: '', weeks: 18 })

// ================= 2. 交互逻辑 =================
const toggleDark = () => {
  isDark.value = !isDark.value
  document.documentElement.classList.toggle('dark', isDark.value)
}

const toggleLang = () => {
  currentLang.value = currentLang.value === 'CN' ? 'EN' : 'CN'
}

// === 新增：处理点击右上角登录/注册 ===
const handleLoginClick = () => {
  if (!isLoggedIn.value) {
    showAuthModal.value = true // 弹出窗口
    authMode.value = 'login'   // 默认显示登录
    authForm.value = { username: '', password: '' } // 清空表单
  }
}

// === 新增：退出登录 ===
const handleLogout = () => {
  if (confirm("确定要退出登录吗？")) {
    isLoggedIn.value = false
    username.value = ''
    localStorage.removeItem('tmc_username') // 清除本地缓存
  }
}

// === 新增：提交注册/登录请求到后端 ===
const submitAuth = async () => {
  if (!authForm.value.username || !authForm.value.password) {
    alert("用户名和密码不能为空！")
    return
  }
  
  try {
    const endpoint = authMode.value === 'login' ? '/api/auth/login' : '/api/auth/register'
    // 向 FastAPI 发送请求
    const response = await axios.post(`${API_BASE}${endpoint}`, {
      username: authForm.value.username,
      password: authForm.value.password
    })
    
    // 如果成功
    isLoggedIn.value = true
    username.value = response.data.username
    localStorage.setItem('tmc_username', username.value) // 保存到浏览器，刷新不掉线
    showAuthModal.value = false // 关闭弹窗
    alert(response.data.message)
    
  } catch (error: any) {
    // 捕获 FastAPI 返回的 400/401 错误并弹窗提示
    const errorMsg = error.response?.data?.detail || "网络请求失败，请检查后端是否启动"
    alert(`操作失败: ${errorMsg}`)
  }
}

// === 新增：控制爬虫 Loading 的状态 ===
const isCrawling = ref(false)
const crawlMessage = ref('')

// === 修改：真实的北大爬虫请求 ===
const crawlPKU = async () => {
  if (!isLoggedIn.value) { alert("请先登录后再进行课表同步操作！"); return; }
  if (!pkuForm.value.username || !pkuForm.value.password) { alert("请输入北大账号和密码！"); return; }

  isCrawling.value = true
  crawlMessage.value = "正在启动北大教务系统爬虫..."
  
  try {
    const response = await axios.post(`${API_BASE}/api/crawl`, {
      username: username.value, // 当前登录的用户
      pku_username: pkuForm.value.username,
      pku_password: pkuForm.value.password,
      pku_weeks: pkuForm.value.weeks,
      bjmu_username: "", // 只要北大，北医留空
      bjmu_password: "",
      bjmu_weeks: bjmuForm.value.weeks
    })
    
    alert("🎉 " + response.data.message)
    // 未来这里会调用获取课表的函数...
    
  } catch (error: any) {
    const errorMsg = error.response?.data?.detail || "网络请求失败"
    alert(`北大课表抓取失败: ${errorMsg}`)
  } finally {
    isCrawling.value = false
  }
}

// === 修改：真实的北医爬虫请求 ===
const crawlBJMU = async () => {
  if (!isLoggedIn.value) { alert("请先登录后再进行课表同步操作！"); return; }
  if (!bjmuForm.value.username || !bjmuForm.value.password) { alert("请输入北医账号和密码！"); return; }

  isCrawling.value = true
  crawlMessage.value = "正在启动北医教务系统爬虫..."
  
  try {
    const response = await axios.post(`${API_BASE}/api/crawl`, {
      username: username.value,
      pku_username: "", // 只要北医，北大留空
      pku_password: "",
      pku_weeks: pkuForm.value.weeks,
      bjmu_username: bjmuForm.value.username,
      bjmu_password: bjmuForm.value.password,
      bjmu_weeks: bjmuForm.value.weeks
    })
    
    alert("🎉 " + response.data.message)
    // 未来这里会调用获取课表的函数...
    
  } catch (error: any) {
    const errorMsg = error.response?.data?.detail || "网络请求失败"
    alert(`北医课表抓取失败: ${errorMsg}`)
  } finally {
    isCrawling.value = false
  }
}

const goToCourseManager = () => { alert("即将跳转到增删改查专用页面！") }

// === 修改：真实的导出请求逻辑 ===
const exportSchedule = async (format: string) => {
  if (!isLoggedIn.value) {
    alert("请先登录并同步课表后再进行导出！")
    return
  }

  // JPG 截图是前端纯本地操作，留给渲染课表之后实现
  if (format === 'JPG') {
    alert("前端网页截图功能 (html2canvas) 将在网格课表渲染完成后接入！")
    return
  }

  try {
    // 1. 根据点击的按钮，匹配对应的后端接口路径和默认文件名
    let endpoint = ''
    let defaultFilename = ''
    
    if (format === 'CSV') {
      endpoint = `/api/export/csv/${username.value}`
      defaultFilename = `${username.value}_WakeUp.csv`
    } else if (format === 'Semester Excel') {
      endpoint = `/api/export/excel/semester/${username.value}`
      defaultFilename = `${username.value}_Semester.xlsx`
    } else if (format === 'Weekly Excel') {
      endpoint = `/api/export/excel/weekly/${username.value}`
      defaultFilename = `${username.value}_Weekly.xlsx`
    }

    // 2. 发送请求，必须指定 responseType 为 blob (二进制大对象)
    const response = await axios.get(`${API_BASE}${endpoint}`, {
      responseType: 'blob' 
    })

    // 3. 拦截后端可能返回的错误流 (如果数据库是空的，后端可能会返回404 JSON)
    if (response.data.type === 'application/json') {
      const reader = new FileReader()
      reader.onload = () => {
        const errorData = JSON.parse(reader.result as string)
        alert(`导出失败: ${errorData.detail}`)
      }
      reader.readAsText(response.data)
      return
    }

    // 4. 在浏览器内存中创建一个指向该文件的临时 URL
    const url = window.URL.createObjectURL(new Blob([response.data]))
    
    // 5. 创建一个看不见的 <a> 标签
    const link = document.createElement('a')
    link.href = url
    
    // 尝试从后端响应头获取真实文件名，如果没有则用默认的
    const contentDisposition = response.headers['content-disposition']
    let finalFilename = defaultFilename
    if (contentDisposition) {
      const filenameMatch = contentDisposition.match(/filename="?(.+)"?/)
      if (filenameMatch && filenameMatch.length === 2) {
        finalFilename = decodeURIComponent(filenameMatch[1])
      }
    }
    
    link.setAttribute('download', finalFilename)
    
    // 6. 模拟点击并清理垃圾
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)

  } catch (error: any) {
    alert("导出失败：您可能还没有同步过课表数据，请先点击上方的同步按钮！")
  }
}

// 导航栏滚动逻辑
const showNavbar = ref(true)
let lastScrollY = 0
const handleScroll = () => {
  const currentScrollY = window.scrollY
  if (currentScrollY > lastScrollY && currentScrollY > 80) { showNavbar.value = false } 
  else { showNavbar.value = true }
  lastScrollY = currentScrollY
}

const getParticleStyle = (index: number) => {
  const size = Math.random() * 4 + 1; const delay = Math.random() * 20; const duration = Math.random() * 10 + 10;
  const x = Math.random() * 100; const y = Math.random() * 100;
  return { width: `${size}px`, height: `${size}px`, left: `${x}%`, top: `${y}%`, animationDelay: `${delay}s`, animationDuration: `${duration}s` }
}

onMounted(() => {
  if (typeof window !== 'undefined') {
    if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) { toggleDark() }
    setTimeout(() => { isVisible.value = true }, 100)
    window.addEventListener('scroll', handleScroll)
    
    // === 新增：页面加载时检查是否已经登录过 ===
    const savedUser = localStorage.getItem('tmc_username')
    if (savedUser) {
      isLoggedIn.value = true
      username.value = savedUser
    }
  }
})

onUnmounted(() => {
  if (typeof window !== 'undefined') { window.removeEventListener('scroll', handleScroll) }
})

</script>

<template>
  <div class="colorful-home">
    
    <nav class="navbar" :class="{ 'animate': isVisible, 'nav-hidden': !showNavbar }">
      <div class="nav-brand">📚 TooManyClasses</div>
      
      <div class="nav-actions">
        <button class="nav-btn lang-toggle" @click="toggleLang">
          {{ currentLang === 'CN' ? '中 / EN' : 'EN / 中' }}
        </button>
        
        <div class="user-area">
          <span v-if="!isLoggedIn" class="login-text" @click="handleLoginClick">注册 / 登录</span>
          <div v-else class="user-profile" @click="handleLogout" title="点击退出登录">
            <span class="username">{{ username }}</span>
            <span class="logout-icon">🚪</span>
          </div>
        </div>

        <button class="nav-btn theme-toggle" @click="toggleDark">
          {{ isDark ? '☀️' : '🌙' }}
        </button>
      </div>
    </nav>

    <div class="background-animation">
      <div class="gradient-orb orb-1"></div>
      <div class="gradient-orb orb-2"></div>
      <div class="gradient-orb orb-3"></div>
      <div class="gradient-orb orb-4"></div>
    </div>
    <div class="particles">
      <div v-for="i in 50" :key="i" class="particle" :style="getParticleStyle(i)"></div>
    </div>
    
    <main class="content">
      <div class="hero-container">
        
        <h1 class="main-title" :class="{ 'animate': isVisible }">
          <span class="title-text">Too Many Classes</span>
          <span class="title-highlight"></span>
        </h1>
        <h2 class="subtitle" :class="{ 'animate': isVisible }">
          <span class="subtitle-text">一站式双校区课表统合管理系统</span>
        </h2>
        <p class="description" :class="{ 'animate': isVisible }">
          还没想好说什么呢
        </p>

        <div class="dual-cards-wrapper" :class="{ 'animate': isVisible }">
          
          <div class="login-card pku-card">
            <h3 class="card-title pku-title">北京大学</h3>
            <div class="input-group">
              <input v-model="pkuForm.username" type="text" placeholder="IAAA 账号" class="custom-input" />
            </div>
            <div class="input-group">
              <input v-model="pkuForm.password" type="password" placeholder="密码" class="custom-input" />
            </div>
            <div class="input-group">
              <span class="input-prefix">本学期周数:</span>
              <input v-model.number="pkuForm.weeks" type="number" class="custom-input number-input" />
            </div>
            <button 
              class="submit-btn pku-btn" 
              :class="{ 'btn-disabled': !isLoggedIn }" 
              @click="crawlPKU"
            >
              同步北大课表
            </button>
          </div>

          <div class="login-card bjmu-card">
            <h3 class="card-title bjmu-title">医学部</h3>
            <div class="input-group">
              <input v-model="bjmuForm.username" type="text" placeholder="北医门户 账号" class="custom-input" />
            </div>
            <div class="input-group">
              <input v-model="bjmuForm.password" type="password" placeholder="密码" class="custom-input" />
            </div>
            <div class="input-group">
              <span class="input-prefix">本学期周数:</span>
              <input v-model.number="bjmuForm.weeks" type="number" class="custom-input number-input" />
            </div>
            <button 
              class="submit-btn bjmu-btn" 
              :class="{ 'btn-disabled': !isLoggedIn }" 
              @click="crawlBJMU"
            >
            同步北医课表
            </button>
          </div>

        </div>

        <div class="scroll-hint" :class="{ 'animate': isVisible }">
          <span>向下滚动查看课表</span>
          <div class="arrow-down">↓</div>
        </div>

      </div>
    </main>

    <section class="preview-section">
      <div class="preview-container">
        
        <h2 class="section-title">课表预览</h2>
        
        <div class="schedule-grid-placeholder">
          <div class="placeholder-content">
            <span class="placeholder-icon">📅</span>
            <p>请先在上方同步数据，课表将在此处渲染</p>
          </div>
        </div>

        <div class="bottom-actions">
          
          <button class="action-btn manage-btn" @click="goToCourseManager">
            <span class="btn-icon">⚙️</span> 手动管理课程
          </button>

          <div class="export-group">
            <span class="export-label">导出为：</span>
            <button class="action-btn export-btn" @click="exportSchedule('CSV')">CSV (适配App)</button>
            <button class="action-btn export-btn" @click="exportSchedule('Semester Excel')">学期总表 (Excel)</button>
            <button class="action-btn export-btn" @click="exportSchedule('Weekly Excel')">周次分表 (Excel)</button>
            <button class="action-btn export-btn" @click="exportSchedule('JPG')">图片 (JPG)</button>
          </div>

        </div>

      </div>
    </section>

    <div v-if="showAuthModal" class="modal-overlay" @click.self="showAuthModal = false">
      <div class="modal-content">
        <h3 class="modal-title">{{ authMode === 'login' ? '系统登录' : '创建新账号' }}</h3>
        
        <div class="modal-body">
          <input v-model="authForm.username" type="text" placeholder="设置本站专属用户名" class="custom-input modal-input" />
          <input v-model="authForm.password" type="password" placeholder="设置密码" class="custom-input modal-input" />
        </div>
        
        <button class="submit-btn auth-btn" @click="submitAuth">
          {{ authMode === 'login' ? '登 录' : '注 册' }}
        </button>
        
        <p class="auth-switch">
          {{ authMode === 'login' ? '没有账号？' : '已有账号？' }}
          <a href="#" @click.prevent="authMode = authMode === 'login' ? 'register' : 'login'">
            {{ authMode === 'login' ? '立即注册' : '去登录' }}
          </a>
        </p>
      </div>

    </div>
    <div v-if="isCrawling" class="crawler-overlay">
      <div class="crawler-content">
        <div class="spinner-container">
          <div class="spinner-ring"></div>
          <div class="spinner-core">🚀</div>
        </div>
        <h3 class="crawler-title">{{ crawlMessage }}</h3>
        <p class="crawler-sub">这可能需要 30 - 60 秒，请耐心等待，不要刷新页面...</p>
      </div>
    </div>

  </div>
</template>

<style scoped>
/* ================= 基础重置 ================= */
* {
  box-sizing: border-box;
}

.colorful-home {
  position: relative; width: 100%; min-height: 100vh; overflow-x: hidden;
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 50%, #dee2e6 100%);
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  color: #212529; transition: background 0.3s ease;
}

/* ================= 导航栏 (优化右上角布局) ================= */
.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  /* 【修改】将上下的 padding 从 1.5rem 砍到了 0.8rem，变得更窄更精致 */
  padding: 0.8rem 3rem;
  position: fixed;
  top: 0;
  width: 100%;
  z-index: 100;
  backdrop-filter: blur(10px);
  background: rgba(255, 255, 255, 0.1);
  border-bottom: 1px solid rgba(255, 255, 255, 0.2);
  /* 【修改】动画速度加快到 0.4s，显得更干脆 */
  opacity: 0;
  transform: translateY(-100%);
  transition: all 0.4s cubic-bezier(0.25, 0.46, 0.45, 0.94);
}

.navbar.animate {
  opacity: 1;
  transform: translateY(0);
}

/* 【新增】往下滚动时触发的隐藏类名，整体向上平移 100% 的高度 */
.navbar.nav-hidden {
  transform: translateY(-100%);
  opacity: 0;
  pointer-events: none;
}

/* 【修改】配合窄条子，把内部的字号和按钮间距也稍微调小一点 */
.nav-brand {
  font-size: 1.25rem;
  font-weight: 800;
}

.nav-actions {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.nav-btn {
  background: none;
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 20px;
  padding: 4px 12px;
  cursor: pointer;
  font-size: 0.9rem;
  font-weight: 600;
  color: inherit;
  transition: all 0.2s;
}

.nav-btn:hover {
  background: rgba(0, 0, 0, 0.05);
}

.theme-toggle {
  padding: 4px 10px;
  border-radius: 50%;
  font-size: 0.9rem;
}

.user-area {
  cursor: pointer;
  font-weight: 600;
  font-size: 0.9rem;
  padding: 4px 12px;
  border-radius: 8px;
  transition: background 0.2s;
}

.user-area:hover {
  background: rgba(0, 0, 0, 0.05);
}

.user-profile {
  display: flex;
  align-items: center;
  gap: 8px;
}

/* ================= 核心内容区 (Hero) ================= */
.content {
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
  z-index: 2;
  padding: 120px 1rem 4rem;
}

.hero-container {
  text-align: center;
  max-width: 1000px;
  width: 100%;
}

.description {
  font-size: 1.1rem;
  color: rgba(33, 37, 41, 0.7);
  max-width: 600px;
  margin: 1rem auto 0;
  line-height: 1.6;
  opacity: 0;
  transform: translateY(50px);
  transition: all 1s cubic-bezier(0.25, 0.46, 0.45, 0.94);
}

.description.animate {
  opacity: 1;
  transform: translateY(0);
  transition-delay: 0.2s;
}

.dark .description {
  color: rgba(255, 255, 255, 0.7);
}

/* ================= 动画入场 ================= */
.main-title,
.subtitle,
.dual-cards-wrapper,
.scroll-hint {
  opacity: 0;
  transform: translateY(50px);
  transition: all 1s cubic-bezier(0.25, 0.46, 0.45, 0.94);
}

.main-title.animate {
  opacity: 1;
  transform: translateY(0);
  transition-delay: 0s;
}

.subtitle.animate {
  opacity: 1;
  transform: translateY(0);
  transition-delay: 0.1s;
}

.dual-cards-wrapper.animate {
  opacity: 1;
  transform: translateY(0);
  transition-delay: 0.3s;
}

.scroll-hint.animate {
  opacity: 1;
  transform: translateY(0);
  transition-delay: 0.6s;
}

/* 标题渐变色 */
.main-title {
  font-size: clamp(3rem, 6vw, 5.5rem);
  font-weight: 800;
  margin: 0 0 0.5rem 0;
  position: relative;
  display: inline-block;
}

.title-text {
  background: linear-gradient(45deg, #0d6efd, #20c997, #6f42c1, #0d6efd);
  background-size: 300% 300%;
  background-clip: text;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  animation: gradient-shift 4s ease-in-out infinite;
  position: relative;
  z-index: 2;
}

.title-highlight {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(45deg, #0d6efd, #20c997, #6f42c1);
  background-size: 300% 300%;
  filter: blur(20px);
  opacity: 0.25;
  z-index: 1;
  animation: gradient-shift 4s ease-in-out infinite;
}

@keyframes gradient-shift {
  0%, 100% {
    background-position: 0% 50%;
  }
  50% {
    background-position: 100% 50%;
  }
}

.subtitle-text {
  font-size: 1.5rem;
  font-weight: 600;
  color: rgba(33, 37, 41, 0.8);
}

.description { 
  font-size: 1.1rem;
  color: rgba(33, 37, 41, 0.7);
  max-width: 600px;
  margin: 1rem auto 0;
  line-height: 1.6;
  opacity: 0;
  transform: translateY(50px); 
  transition: all 1s cubic-bezier(0.25, 0.46, 0.45, 0.94);
 }
.description.animate { 
  opacity: 1; 
  transform: translateY(0); 
  transition-delay: 0.2s; }
.dark .description { 
  color: rgba(255,255,255,0.7);
 }

/* ================= 双校区卡片布局 (Flexbox) ================= */
.dual-cards-wrapper {
  display: flex;
  justify-content: center;
  gap: 1.5rem;
  margin-top: 4rem;
  flex-wrap: wrap;
}

/* 大幅缩小卡片：min-width改到250，max-width改到320，减小padding */
.login-card {
  flex: 1;
  min-width: 250px;
  max-width: 320px;
  padding: 1.5rem;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.5);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.6);
  box-shadow: 0 15px 35px rgba(0, 0, 0, 0.05);
  text-align: left;
}

/* 缩小卡片内部元素的字号和间距 */
.card-title {
  margin: 0 0 1rem;
  font-size: 1.1rem;
  font-weight: 700;
  text-align: center;
}

.pku-title {
  color: #8A0000;
}

.bjmu-title {
  color: #007A5E;
}

.input-group {
  display: flex;
  align-items: center;
  margin-bottom: 0.8rem;
}

.input-prefix {
  font-size: 0.85rem;
  font-weight: 600;
  margin-right: 8px;
  color: #666;
  white-space: nowrap;
}

.custom-input {
  flex: 1;
  width: 100%;
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid rgba(0, 0, 0, 0.1);
  background: rgba(255, 255, 255, 0.8);
  outline: none;
  transition: all 0.2s;
  font-size: 0.9rem;
  font-weight: 500;
}

.custom-input:focus {
  border-color: #0d6efd;
  box-shadow: 0 0 0 3px rgba(13, 110, 253, 0.1);
}

.number-input {
  text-align: center;
  font-weight: bold;
}

/* ================= 爬虫按钮基础样式 ================= */
.submit-btn {
  width: 100%;
  padding: 12px;
  margin-top: 0.5rem;
  border-radius: 10px;
  border: none;
  font-size: 1rem;
  font-weight: 700;
  color: white;
  cursor: pointer;
  transition: all 0.3s ease;
}

/* ================= 登录后的激活状态 (彩色) ================= */
/* 北大专属红 */
.pku-btn {
  background: linear-gradient(135deg, #c8161e 0%, #8A0000 100%);
}

.pku-btn:not(.btn-disabled):hover {
  box-shadow: 0 8px 20px rgba(200, 22, 30, 0.3);
  transform: translateY(-2px);
}

/* 北医专属绿 (纯正医学绿) */
.bjmu-btn {
  background: linear-gradient(135deg, #00966B 0%, #006648 100%); 
}

.bjmu-btn:not(.btn-disabled):hover {
  box-shadow: 0 8px 20px rgba(0, 150, 107, 0.3); 
  transform: translateY(-2px);
}

/* ================= 未登录的置灰状态 ================= */
/* 注意这里用 !important 强制覆盖彩色 */
.btn-disabled {
  background: #e0e0e0 !important;
  color: #999999 !important;
  box-shadow: none !important;
  cursor: not-allowed !important;
  transform: none !important;
}

/* 深色模式下的置灰状态 */
.dark .btn-disabled {
  background: #333333 !important;
  color: #666666 !important;
  border: 1px solid #444444 !important;
}

/* ================= 滚动提示 ================= */
.scroll-hint {
  margin-top: 4rem;
  color: #666;
  font-weight: 600;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.arrow-down {
  animation: bounce 2s infinite;
  font-size: 1.5rem;
}

@keyframes bounce {
  0%, 20%, 50%, 80%, 100% {
    transform: translateY(0);
  }
  40% {
    transform: translateY(-10px);
  }
  60% {
    transform: translateY(-5px);
  }
}

/* ================= 课表预览区 ================= */
.preview-section {
  width: 100%;
  padding: 2rem 2rem 6rem;
  background: rgba(255, 255, 255, 0.3);
  display: flex;
  justify-content: center;
  position: relative;
  z-index: 2;
}

.preview-container {
  max-width: 1200px;
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.section-title {
  font-size: 2.5rem;
  font-weight: 800;
  text-align: center;
  margin-bottom: 1rem;
  color: inherit;
}

.schedule-grid-placeholder {
  width: 100%;
  height: 500px;
  border-radius: 20px;
  border: 2px dashed rgba(0, 0, 0, 0.2);
  display: flex;
  justify-content: center;
  align-items: center;
  background: rgba(255, 255, 255, 0.4);
  backdrop-filter: blur(10px);
}

.placeholder-content {
  text-align: center;
  color: #666;
  font-weight: 600;
  font-size: 1.1rem;
}

.placeholder-icon {
  font-size: 4rem;
  display: block;
  margin-bottom: 1rem;
  opacity: 0.5;
}

/* ================= 底部操作区 ================= */
.bottom-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 1.5rem;
  margin-top: 1rem;
}

.action-btn {
  padding: 12px 24px;
  border-radius: 12px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  border: none;
  transition: all 0.2s;
  display: flex;
  align-items: center;
  gap: 8px;
}

.manage-btn {
  background: rgba(0, 0, 0, 0.8);
  color: white;
}

.manage-btn:hover {
  background: rgba(0, 0, 0, 0.9);
  transform: translateY(-2px);
}

.export-group {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.export-label {
  font-weight: 700;
  color: #555;
}

/* 统一的导出按钮样式：磨砂白底，悬浮变主题蓝 */
.export-btn {
  background: rgba(255, 255, 255, 0.8);
  color: #333;
  border: 1px solid rgba(0, 0, 0, 0.2);
}

.export-btn:hover {
  background: #0d6efd;
  color: white;
  border-color: #0d6efd;
  transform: translateY(-2px);
}

.dark .export-label {
  color: #ccc;
}

.dark .manage-btn {
  background: rgba(255, 255, 255, 0.9);
  color: black;
}

/* 深色模式下的统一导出按钮 */
.dark .export-btn {
  background: rgba(0, 0, 0, 0.4);
  color: #eee;
  border-color: rgba(255, 255, 255, 0.2);
}

.dark .export-btn:hover {
  background: #20c997;
  color: white;
  border-color: #20c997;
}

/* ================= 深色模式适配 ================= */
.dark .colorful-home {
  background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #16213e 100%);
  color: white;
}

.dark .navbar {
  background: rgba(0, 0, 0, 0.2);
  border-bottom-color: rgba(255, 255, 255, 0.1);
}

.dark .nav-btn {
  border-color: rgba(255, 255, 255, 0.2);
}

.dark .nav-btn:hover,
.dark .user-area:hover {
  background: rgba(255, 255, 255, 0.1);
}

.dark .subtitle-text,
.dark .input-prefix {
  color: rgba(255, 255, 255, 0.8);
}

.dark .login-card {
  background: rgba(30, 30, 40, 0.6);
  border-color: rgba(255, 255, 255, 0.1);
}

.dark .pku-title {
  color: #ff6b6b;
}

.dark .bjmu-title {
  color: #20c997; /* 深色模式下替换为更亮眼的薄荷绿 */
}

.dark .custom-input {
  background: rgba(0, 0, 0, 0.3);
  border-color: rgba(255, 255, 255, 0.1);
  color: white;
}

.dark .scroll-hint {
  color: rgba(255, 255, 255, 0.6);
}

.dark .preview-section {
  background: rgba(0, 0, 0, 0.3);
}

.dark .schedule-grid-placeholder {
  border-color: rgba(255, 255, 255, 0.2);
  background: rgba(30, 30, 40, 0.5);
}

.dark .placeholder-content {
  color: rgba(255, 255, 255, 0.6);
}

.dark .export-label {
  color: #ccc;
}

.dark .manage-btn {
  background: rgba(255, 255, 255, 0.9);
  color: black;
}

/* 暗黑光晕与粒子 */
.dark .orb-1 {
  background: linear-gradient(45deg, #4facfe, #00f2fe);
  opacity: 0.15;
}

.dark .orb-2 {
  background: linear-gradient(45deg, #43e97b, #38f9d7);
  opacity: 0.15;
}

.dark .orb-3 {
  background: linear-gradient(45deg, #fa709a, #fee140);
  opacity: 0.15;
}

.dark .orb-4 {
  background: linear-gradient(45deg, #667eea, #764ba2);
  opacity: 0.15;
}

.dark .particle {
  background: rgba(255, 255, 255, 0.6);
}

/* 原汁原味的动画保留区 */
.background-animation {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  overflow: hidden;
  z-index: 0;
  pointer-events: none;
}

.gradient-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(60px);
  opacity: 0.4;
}

.orb-1 {
  width: 400px;
  height: 400px;
  background: linear-gradient(45deg, #4facfe, #00f2fe);
  top: 5%;
  left: 5%;
  animation: float 20s ease-in-out infinite;
}

.orb-2 {
  width: 350px;
  height: 350px;
  background: linear-gradient(45deg, #43e97b, #38f9d7);
  top: 60%;
  right: 10%;
  animation: float 25s ease-in-out infinite reverse;
}

.orb-3 {
  width: 300px;
  height: 300px;
  background: linear-gradient(45deg, #fa709a, #fee140);
  bottom: 10%;
  left: 20%;
  animation: float 30s ease-in-out infinite;
}

.orb-4 {
  width: 200px;
  height: 200px;
  background: linear-gradient(45deg, #667eea, #764ba2);
  top: 20%;
  right: 25%;
  animation: float 22s ease-in-out infinite reverse;
}

@keyframes float {
  0%, 100% {
    transform: translateY(0px) rotate(0deg);
  }
  25% {
    transform: translateY(-20px) rotate(90deg);
  }
  50% {
    transform: translateY(-40px) rotate(180deg);
  }
  75% {
    transform: translateY(-20px) rotate(270deg);
  }
}

.particles {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 1;
}

.particles {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  pointer-events: none;
  z-index: 1;
}

.particle {
  position: absolute;
  background: rgba(33, 37, 41, 0.3);
  border-radius: 50%;
  animation: particle-float linear infinite;
}

@keyframes particle-float {
  0% {
    transform: translateY(100vh) rotate(0deg);
    opacity: 0;
  }
  10% {
    opacity: 1;
  }
  90% {
    opacity: 1;
  }
  100% {
    transform: translateY(-100px) rotate(360deg);
    opacity: 0;
  }
}

/* ================= 弹窗样式 (Modal) ================= */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  background: rgba(0, 0, 0, 0.4);
  backdrop-filter: blur(5px);
  -webkit-backdrop-filter: blur(5px);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
  animation: fadeIn 0.3s ease;
}

.modal-content {
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  padding: 2.5rem;
  border-radius: 20px;
  width: 90%;
  max-width: 400px;
  box-shadow: 0 25px 50px rgba(0,0,0,0.1);
  border: 1px solid rgba(255,255,255,0.6);
  transform: translateY(0);
  animation: slideUp 0.3s ease;
}

.modal-title {
  text-align: center;
  font-size: 1.5rem;
  font-weight: 800;
  margin: 0 0 1.5rem;
  color: #333;
}

.modal-input {
  margin-bottom: 1rem;
  padding: 12px 16px;
  background: rgba(255, 255, 255, 0.9);
}

.auth-btn {
  background: linear-gradient(135deg, #0d6efd 0%, #6f42c1 100%);
  margin-top: 0.5rem;
}

.auth-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(13, 110, 253, 0.3);
}

.auth-switch {
  text-align: center;
  margin-top: 1.5rem;
  font-size: 0.9rem;
  color: #666;
}

.auth-switch a {
  color: #0d6efd;
  font-weight: 600;
  text-decoration: none;
}

.auth-switch a:hover {
  text-decoration: underline;
}

.logout-icon {
  margin-left: 5px;
  font-size: 1.1rem;
}

@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
@keyframes slideUp { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }

/* 深色模式下的弹窗 */
.dark .modal-content {
  background: rgba(30, 30, 40, 0.75);
  border-color: rgba(255, 255, 255, 0.1);
}
.dark .modal-title { color: #eee; }
.dark .auth-switch { color: #aaa; }
.dark .auth-switch a { color: #4facfe; }

/* ================= 爬虫加载动画 ================= */
.crawler-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  background: rgba(255, 255, 255, 0.7);
  backdrop-filter: blur(15px);
  -webkit-backdrop-filter: blur(15px);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 9999;
}

.dark .crawler-overlay {
  background: rgba(10, 10, 10, 0.8);
}

.crawler-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}

.spinner-container {
  position: relative;
  width: 100px;
  height: 100px;
  display: flex;
  justify-content: center;
  align-items: center;
  margin-bottom: 2rem;
}

.spinner-ring {
  position: absolute;
  width: 100%;
  height: 100%;
  border: 4px solid transparent;
  border-top-color: #0d6efd;
  border-right-color: #20c997;
  border-bottom-color: #6f42c1;
  border-radius: 50%;
  animation: spin 1.5s linear infinite;
}

.spinner-core {
  font-size: 2rem;
  animation: pulse 1.5s ease-in-out infinite alternate;
}

.crawler-title {
  font-size: 1.5rem;
  font-weight: 800;
  color: #333;
  margin: 0 0 0.5rem 0;
  background: linear-gradient(90deg, #0d6efd, #20c997);
  background-clip: text;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.dark .crawler-title {
  background: linear-gradient(90deg, #4facfe, #00f2fe);
  background-clip: text;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.crawler-sub {
  color: #666;
  font-weight: 500;
  font-size: 1rem;
  margin: 0;
}

.dark .crawler-sub {
  color: #aaa;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

@keyframes pulse {
  0% { transform: scale(0.8); opacity: 0.7; }
  100% { transform: scale(1.1); opacity: 1; }
}

/* ================= 移动端响应式优化 ================= */
@media (max-width: 600px) {
  .nav-brand { display: none; } /* 窄屏隐藏左侧Logo */
  .navbar { padding: 1rem; }
  .nav-actions { width: 100%; justify-content: space-around; gap: 0.5rem; }
}

</style>