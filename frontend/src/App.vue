<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'

// ================= 1. 状态管理 =================
// 界面设置
const isDark = ref(false)
const isVisible = ref(false)
const currentLang = ref('CN') // 语言切换：CN 或 EN

// 用户状态
const isLoggedIn = ref(false) // 是否已登录
const username = ref('Student123')

// 双校区表单数据
const pkuForm = ref({ username: '', password: '', weeks: 16 })
const bjmuForm = ref({ username: '', password: '', weeks: 18 })

// ================= 2. 交互逻辑 =================
// 切换黑白模式
const toggleDark = () => {
  isDark.value = !isDark.value
  document.documentElement.classList.toggle('dark', isDark.value)
}

// 切换语言
const toggleLang = () => {
  currentLang.value = currentLang.value === 'CN' ? 'EN' : 'CN'
}

// 登录按钮点击事件 (占位)
const handleLoginClick = () => {
  if (!isLoggedIn.value) {
    alert("接下来我们会在这里弹出一个登录/注册框！")
    // 测试用：模拟登录成功
    // isLoggedIn.value = true 
  }
}

// 爬虫按钮点击事件
const crawlPKU = () => {
  if (!isLoggedIn.value) {
    alert("请先登录后再进行课表同步操作！")
    return
  }
  alert(`准备调用后端API爬取北大课表...\n账号: ${pkuForm.value.username}\n周数: ${pkuForm.value.weeks}`)
}

const crawlBJMU = () => {
  if (!isLoggedIn.value) {
    alert("请先登录后再进行课表同步操作！")
    return
  }
  alert(`准备调用后端API爬取北医课表...\n账号: ${bjmuForm.value.username}\n周数: ${bjmuForm.value.weeks}`)
}

// 控制导航栏显示/隐藏
const showNavbar = ref(true)
let lastScrollY = 0

const handleScroll = () => {
  const currentScrollY = window.scrollY
  // 往下滚动且距离顶部超过 80px 时隐藏，往上滚动时重新显示
  if (currentScrollY > lastScrollY && currentScrollY > 80) {
    showNavbar.value = false
  } else {
    showNavbar.value = true
  }
  lastScrollY = currentScrollY
}

// 修改原有的 onMounted，并加上 onUnmounted
onMounted(() => {
  if (typeof window !== 'undefined') {
    if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
      toggleDark()
    }
    setTimeout(() => { isVisible.value = true }, 100)
    
    // 注册滚动监听
    window.addEventListener('scroll', handleScroll)
  }
})

onUnmounted(() => {
  if (typeof window !== 'undefined') {
    // 离开页面时移除监听，养成好习惯
    window.removeEventListener('scroll', handleScroll)
  }
})

// 跳转课程管理页面
const goToCourseManager = () => {
  alert("即将跳转到增删改查专用页面！")
}

// 导出课表
const exportSchedule = (format: string) => {
  if (format === 'JPG') {
    alert("准备在前端使用 html2canvas 截取网格生成 JPG！")
  } else {
    alert(`准备调用后端导出接口，格式：${format}`)
  }
}

// ================= 3. 粒子生成逻辑 =================
const getParticleStyle = (index: number) => {
  const size = Math.random() * 4 + 1
  const delay = Math.random() * 20
  const duration = Math.random() * 10 + 10
  const x = Math.random() * 100
  const y = Math.random() * 100
  
  return {
    width: `${size}px`,
    height: `${size}px`,
    left: `${x}%`,
    top: `${y}%`,
    animationDelay: `${delay}s`,
    animationDuration: `${duration}s`
  }
}

onMounted(() => {
  if (typeof window !== 'undefined') {
    if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
      toggleDark()
    }
    setTimeout(() => { isVisible.value = true }, 100)
  }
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
        
        <div class="user-area" @click="handleLoginClick">
          <span v-if="!isLoggedIn" class="login-text">注册 / 登录</span>
          <div v-else class="user-profile">
            <span class="username">{{ username }}</span>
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
          <span class="title-text">TooManyClasses</span>
          <span class="title-highlight"></span>
        </h1>
        <h2 class="subtitle" :class="{ 'animate': isVisible }">
          <span class="subtitle-text">双校区课表统合管理系统</span>
        </h2>
        <p class="description" :class="{ 'animate': isVisible }">
          一键爬取北大与北医双校区课表，消除时间冲突，生成专属精美排版。<br>
          告别繁琐的教务系统，让选课与日程管理变得无比优雅。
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
            <button class="submit-btn pku-btn" @click="crawlPKU">同步北大课表</button>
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
            <button class="submit-btn bjmu-btn" @click="crawlBJMU">同步北医课表</button>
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

/* ================= 移动端响应式优化 ================= */
@media (max-width: 600px) {
  .nav-brand { display: none; } /* 窄屏隐藏左侧Logo */
  .navbar { padding: 1rem; }
  .nav-actions { width: 100%; justify-content: space-around; gap: 0.5rem; }
}

</style>