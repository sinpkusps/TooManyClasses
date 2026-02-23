<template>
  <div class="goal-section">
    <!-- 背景装饰 -->
    <div class="background-decoration">
      <div class="gradient-orb orb-1"></div>
      <div class="gradient-orb orb-2"></div>
      <div class="gradient-orb orb-3"></div>
    </div>
    
    <!-- 主要内容 -->
    <div class="content-container">
      <!-- 标题区域 -->
      <div class="title-section">
        <h1 class="main-title fade-in-element" :class="{ 'animate': isVisible }">Our Goal</h1>
        <h2 class="subtitle regusame-text fade-in-element" :class="{ 'animate': isVisible }">ReguSAMe</h2>
      </div>
      
      <!-- 描述文字 -->
      <div class="description-section">
        <p class="description fade-in-element" :class="{ 'animate': isVisible }">
          We aim to achieve negative feedback <strong class="highlight">Regulation</strong> of intracellular <strong class="highlight">SAM</strong> concentration by an RNA <strong class="highlight">element</strong>.
        </p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'

// 响应式状态
const isVisible = ref(false)
const animationTriggered = ref(false)

// 滚动检测
const handleScroll = () => {
  // 确保在客户端环境中执行
  if (typeof window === 'undefined' || typeof document === 'undefined') {
    return
  }
  
  const goalSection = document.querySelector('.goal-section')
  if (goalSection && !animationTriggered.value) {
    const rect = goalSection.getBoundingClientRect()
    const windowHeight = window.innerHeight
    
    // 当元素进入视口中心区域时触发动画
    if (rect.top < windowHeight * 0.6 && rect.bottom > windowHeight * 0.4) {
      isVisible.value = true
      animationTriggered.value = true
    }
  }
}

onMounted(() => {
  // 确保在客户端环境中执行
  if (typeof window === 'undefined') {
    return
  }
  
  window.addEventListener('scroll', handleScroll)
  handleScroll() // 初始检查
})

onUnmounted(() => {
  // 确保在客户端环境中执行
  if (typeof window === 'undefined') {
    return
  }
  
  window.removeEventListener('scroll', handleScroll)
})
</script>

<style scoped>
/* 使用系统字体替代Google Fonts */

/* 默认浅色模式样式 */
.goal-section {
  width: 100%;
  min-height: 100vh;
  position: relative;
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 25%, #dee2e6 50%, #ced4da 75%, #adb5bd 100%);
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 4rem 2rem;
  box-sizing: border-box;
  color: #212529;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

/* 浮现动画基础样式 */
.fade-in-element {
  opacity: 0;
  transform: translateY(50px);
  transition: all 0.8s cubic-bezier(0.25, 0.46, 0.45, 0.94);
}

.fade-in-element.animate {
  opacity: 1;
  transform: translateY(0);
}

/* 逐行浮现延迟 */
.main-title.fade-in-element.animate {
  transition-delay: 0.2s;
}

.subtitle.fade-in-element.animate {
  transition-delay: 0.6s;
}

.description.fade-in-element.animate {
  transition-delay: 1.0s;
}

/* 背景装饰 */
.background-decoration {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
  z-index: 1;
}

.gradient-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.3;
  animation: float 20s ease-in-out infinite;
}

/* 浅色模式下的球体颜色 */
.orb-1 {
  width: 300px;
  height: 300px;
  background: linear-gradient(45deg, #ffc107, #fd7e14);
  top: 10%;
  left: 10%;
  animation-delay: 0s;
  opacity: 0.4;
}

.orb-2 {
  width: 250px;
  height: 250px;
  background: linear-gradient(45deg, #20c997, #198754);
  top: 60%;
  right: 15%;
  animation-delay: -7s;
  opacity: 0.4;
}

.orb-3 {
  width: 200px;
  height: 200px;
  background: linear-gradient(45deg, #0d6efd, #6610f2);
  bottom: 20%;
  left: 20%;
  animation-delay: -14s;
  opacity: 0.4;
}

@keyframes float {
  0%, 100% {
    transform: translateY(0px) rotate(0deg);
  }
  25% {
    transform: translateY(-30px) rotate(90deg);
  }
  50% {
    transform: translateY(-60px) rotate(180deg);
  }
  75% {
    transform: translateY(-30px) rotate(270deg);
  }
}

/* 内容容器 */
.content-container {
  position: relative;
  z-index: 2;
  text-align: center;
  max-width: 1000px;
  width: 100%;
}

/* 标题区域 */
.title-section {
  margin-bottom: 3rem;
}

/* 浅色模式下的主标题 */
.main-title {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  font-size: clamp(3rem, 8vw, 5rem);
  font-weight: 700;
  color: #212529;
  margin: 0 0 1rem 0;
  line-height: 1.2;
  text-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  letter-spacing: 0.02em;
}

.subtitle {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  font-size: clamp(3rem, 8vw, 5rem);
  font-weight: 700;
  margin: 0;
  line-height: 1.2;
  letter-spacing: 0.02em;
}

/* 浅色模式下的ReguSAMe动画效果 */
.regusame-text {
  background: linear-gradient(135deg, #dc3545 0%, #20c997 25%, #0d6efd 50%, #6f42c1 75%, #dc3545 100%);
  background-size: 300% 300%;
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  animation: gradientShift 4s ease-in-out infinite, textGlow 3s ease-in-out infinite alternate;
  position: relative;
}

@keyframes gradientShift {
  0%, 100% {
    background-position: 0% 50%;
  }
  50% {
    background-position: 100% 50%;
  }
}

@keyframes textGlow {
  0% {
    filter: drop-shadow(0 0 10px rgba(220, 53, 69, 0.4)) 
            drop-shadow(0 0 20px rgba(32, 201, 151, 0.3))
            drop-shadow(0 0 30px rgba(13, 110, 253, 0.2));
  }
  100% {
    filter: drop-shadow(0 0 20px rgba(220, 53, 69, 0.6)) 
            drop-shadow(0 0 30px rgba(32, 201, 151, 0.5))
            drop-shadow(0 0 40px rgba(13, 110, 253, 0.4));
  }
}

/* 描述区域 */
.description-section {
  margin-top: 2rem;
}

/* 浅色模式下的描述文字 */
.description {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  font-size: clamp(1.2rem, 3vw, 1.8rem);
  font-weight: 400;
  color: rgba(33, 37, 41, 0.8);
  line-height: 1.6;
  margin: 0;
  max-width: 800px;
  margin-left: auto;
  margin-right: auto;
  text-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  letter-spacing: 0.01em;
}

/* 浅色模式下的高亮文字样式 */
.highlight {
  font-weight: 700;
  color: #212529;
  background: linear-gradient(135deg, #dc3545 0%, #20c997 100%);
  background-size: 200% 200%;
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  animation: highlightGlow 2s ease-in-out infinite alternate;
  text-shadow: 0 0 8px rgba(220, 53, 69, 0.3);
}

@keyframes highlightGlow {
  0% {
    background-position: 0% 50%;
    filter: brightness(1);
  }
  100% {
    background-position: 100% 50%;
    filter: brightness(1.1);
  }
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .goal-section {
    padding: 3rem 1.5rem;
  }
  
  .title-section {
    margin-bottom: 2.5rem;
  }
  
  .description-section {
    margin-top: 1.5rem;
  }
}

@media (max-width: 768px) {
  .goal-section {
    padding: 2rem 1rem;
    min-height: 80vh;
  }
  
  .title-section {
    margin-bottom: 2rem;
  }
  
  .description-section {
    margin-top: 1rem;
  }
  
  .gradient-orb {
    filter: blur(60px);
  }
  
  .orb-1 {
    width: 200px;
    height: 200px;
  }
  
  .orb-2 {
    width: 150px;
    height: 150px;
  }
  
  .orb-3 {
    width: 120px;
    height: 120px;
  }
}

@media (max-width: 480px) {
  .goal-section {
    padding: 1.5rem 0.5rem;
    min-height: 70vh;
  }
  
  .title-section {
    margin-bottom: 1.5rem;
  }
  
  .description-section {
    margin-top: 0.5rem;
  }
  
  .gradient-orb {
    filter: blur(40px);
    opacity: 0.2;
  }
  
  .orb-1 {
    width: 150px;
    height: 150px;
  }
  
  .orb-2 {
    width: 120px;
    height: 120px;
  }
  
  .orb-3 {
    width: 100px;
    height: 100px;
  }
}

/* 深色模式样式 */
.dark .goal-section {
  background: linear-gradient(135deg, #0f0f23 0%, #1a1a2e 25%, #16213e 50%, #0f3460 75%, #533483 100%);
  color: #ffffff;
}

.dark .orb-1 {
  background: linear-gradient(45deg, #00f5ff, #ff6b9d);
  opacity: 0.3;
}

.dark .orb-2 {
  background: linear-gradient(45deg, #8b5cf6, #06ffa5);
  opacity: 0.3;
}

.dark .orb-3 {
  background: linear-gradient(45deg, #ff6b9d, #00f5ff);
  opacity: 0.3;
}

.dark .main-title {
  color: #ffffff;
  text-shadow: 0 4px 20px rgba(255, 255, 255, 0.1);
}

.dark .regusame-text {
  background: linear-gradient(135deg, #00f5ff 0%, #ff6b9d 25%, #8b5cf6 50%, #06ffa5 75%, #00f5ff 100%);
  background-size: 300% 300%;
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
}

.dark .description {
  color: #e0e0e0;
  text-shadow: 0 2px 10px rgba(0, 0, 0, 0.3);
}

.dark .highlight {
  color: #ffffff;
  background: linear-gradient(135deg, #00f5ff 0%, #ff6b9d 100%);
  background-size: 200% 200%;
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  text-shadow: 0 0 10px rgba(0, 245, 255, 0.3);
}

/* 高对比度模式 */
@media (prefers-contrast: high) {
  .main-title {
    color: #000000;
    text-shadow: 0 1px 2px rgba(255, 255, 255, 0.8);
  }
  
  .description {
    color: #000000;
    text-shadow: 0 1px 2px rgba(255, 255, 255, 0.8);
  }
  
  .highlight {
    color: #000000;
    background: none;
    -webkit-text-fill-color: #000000;
    text-shadow: 0 0 3px rgba(220, 53, 69, 0.8);
  }
  
  .regusame-text {
    color: #000000;
    background: none;
    -webkit-text-fill-color: #000000;
    text-shadow: 0 0 3px rgba(220, 53, 69, 0.8);
  }
  
  .dark .main-title {
    color: #ffffff;
    text-shadow: 0 2px 4px rgba(0, 0, 0, 0.8);
  }
  
  .dark .description {
    color: #ffffff;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.8);
  }
  
  .dark .highlight {
    color: #ffffff;
    background: none;
    -webkit-text-fill-color: #ffffff;
    text-shadow: 0 0 5px rgba(0, 245, 255, 0.8);
  }
  
  .dark .regusame-text {
    color: #ffffff;
    background: none;
    -webkit-text-fill-color: #ffffff;
    text-shadow: 0 0 5px rgba(0, 245, 255, 0.8);
  }
}

/* 减少动画模式 */
@media (prefers-reduced-motion: reduce) {
  .regusame-text {
    animation: none;
    background: linear-gradient(135deg, #dc3545 0%, #20c997 100%);
    -webkit-text-fill-color: transparent;
  }
  
  .highlight {
    animation: none;
    background: linear-gradient(135deg, #dc3545 0%, #20c997 100%);
    -webkit-text-fill-color: transparent;
  }
  
  .gradient-orb {
    animation: none;
  }
  
  .fade-in-element {
    opacity: 1;
    transform: translateY(0);
    transition: none;
  }
  
  .fade-in-element.animate {
    opacity: 1;
    transform: translateY(0);
  }
  
  .dark .regusame-text {
    background: linear-gradient(135deg, #00f5ff 0%, #ff6b9d 100%);
    -webkit-text-fill-color: transparent;
  }
  
  .dark .highlight {
    background: linear-gradient(135deg, #00f5ff 0%, #ff6b9d 100%);
    -webkit-text-fill-color: transparent;
  }
}
</style>