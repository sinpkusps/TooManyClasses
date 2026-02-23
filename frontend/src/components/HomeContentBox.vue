<template>
  <div class="home-content-box">
    <div class="container">
      <div 
        v-for="(item, index) in contentItems" 
        :key="index"
        class="content-item"
        :class="[
          `direction-${item.config.direction}`,
          { 'visible': item.visible }
        ]"
        :style="{ '--animation-delay': `${index * 0.2}s` }"
      >
        <div class="content-wrapper">
          <!-- 图片容器 -->
          <div class="image-container">
            <img 
              :src="item.image" 
              :alt="item.title"
              class="content-image"
            />
            <div class="image-overlay"></div>
          </div>
          
          <!-- 文字内容 -->
          <div class="text-content">
            <h3 class="content-title">{{ item.title }}</h3>
            <p class="content-description">{{ item.description }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'

// 定义内容项接口
interface ContentItem {
  title: string
  description: string
  image: string
  config: {
    direction: 'left' | 'right'
  }
  visible?: boolean
}

// 定义props
interface Props {
  contentList: ContentItem[]
}

const props = defineProps<Props>()

// 响应式数据
const contentItems = ref<Array<ContentItem & { visible: boolean }>>([])

// 初始化内容项
const initializeItems = () => {
  contentItems.value = props.contentList.map(item => ({
    ...item,
    visible: false
  }))
}

// 滚动处理函数
const handleScroll = () => {
  // 确保在客户端环境中执行
  if (typeof window === 'undefined' || typeof document === 'undefined') {
    return
  }
  
  const scrollY = window.scrollY
  const windowHeight = window.innerHeight
  
  contentItems.value.forEach((item, index) => {
    const element = document.querySelector(`.home-content-box .content-item:nth-child(${index + 1})`) as HTMLElement
    if (!element) return
    
    const rect = element.getBoundingClientRect()
    const elementTop = rect.top
    const elementHeight = rect.height
    
    // 当元素进入视口时显示
    if (elementTop < windowHeight * 0.8 && elementTop > -elementHeight) {
      item.visible = true
    } else {
      item.visible = false
    }
  })
}

// 节流函数
const throttle = (func: Function, delay: number) => {
  let timeoutId: ReturnType<typeof setTimeout> | undefined
  let lastExecTime = 0
  return function (...args: any[]) {
    const currentTime = Date.now()
    
    if (currentTime - lastExecTime > delay) {
      func.apply(this, args)
      lastExecTime = currentTime
    } else {
      clearTimeout(timeoutId)
      timeoutId = setTimeout(() => {
        func.apply(this, args)
        lastExecTime = Date.now()
      }, delay - (currentTime - lastExecTime))
    }
  }
}

// 节流后的滚动处理
const throttledHandleScroll = throttle(handleScroll, 16)

onMounted(() => {
  initializeItems()
  
  // 确保在客户端环境中执行
  if (typeof window === 'undefined') {
    return
  }
  
  window.addEventListener('scroll', throttledHandleScroll)
  // 初始检查
  setTimeout(handleScroll, 100)
})

onUnmounted(() => {
  // 确保在客户端环境中执行
  if (typeof window === 'undefined') {
    return
  }
  
  window.removeEventListener('scroll', throttledHandleScroll)
})
</script>

<style scoped>
/* 确保所有元素使用border-box */
.home-content-box *,
.home-content-box *::before,
.home-content-box *::after {
  box-sizing: border-box;
}

.home-content-box {
  width: 100%;
  background: var(--vp-c-bg-soft);
  padding: 6rem 0;
  overflow: hidden;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 2rem;
  width: 100%;
}

.content-item {
  margin-bottom: 2rem;
  opacity: 0;
  transform: translateX(-100px);
  transition: all 0.8s cubic-bezier(0.25, 0.46, 0.45, 0.94);
  transition-delay: var(--animation-delay, 0s);
}

.content-item:last-child {
  margin-bottom: 0;
}

/* 右侧方向的内容项 */
.content-item.direction-right {
  transform: translateX(100px);
}

/* 可见状态 */
.content-item.visible {
  opacity: 1;
  transform: translateX(0);
}

.content-wrapper {
  display: flex;
  align-items: center;
  gap: 4rem;
}

/* 左侧方向：图片在左，文字在右 */
.direction-left .content-wrapper {
  flex-direction: row;
}

/* 右侧方向：图片在右，文字在左 */
.direction-right .content-wrapper {
  flex-direction: row-reverse;
}

.image-container {
  flex: 0 0 45%;
  position: relative;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.image-container:hover {
  transform: translateY(-8px);
  box-shadow: 0 30px 60px rgba(0, 0, 0, 0.15);
}

.content-image {
  width: 100%;
  height: 300px;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.image-container:hover .content-image {
  transform: scale(1.05);
}

.image-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, rgba(0, 0, 0, 0.1) 0%, rgba(0, 0, 0, 0.3) 100%);
  opacity: 0;
  transition: opacity 0.3s ease;
}

.image-container:hover .image-overlay {
  opacity: 1;
}

.text-content {
  flex: 1;
  padding: 2rem 0;
}

.content-title {
  font-size: 2.5rem;
  font-weight: 700;
  margin: 0 0 1.5rem 0;
  color: var(--vp-c-text-1);
  line-height: 1.2;
  background: linear-gradient(135deg, var(--vp-c-brand) 0%, var(--vp-c-brand-light) 100%);
  background-clip: text;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.content-description {
  font-size: 1.1rem;
  line-height: 1.8;
  color: var(--vp-c-text-2);
  margin: 0;
  text-align: justify;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .content-wrapper {
    gap: 3rem;
  }
  
  .image-container {
    flex: 0 0 50%;
  }
  
  .content-title {
    font-size: 2.2rem;
  }
  
  .content-description {
    font-size: 1rem;
  }
}

@media (max-width: 900px) {
  .home-content-box {
    padding: 5rem 0;
  }
  
  .container {
    padding: 0 1.8rem;
  }
  
  .content-item {
    margin-bottom: 7rem;
  }
  
  .content-wrapper {
    gap: 2.5rem;
  }
  
  .content-title {
    font-size: 2.1rem;
  }
  
  .content-description {
    font-size: 1.05rem;
  }
}

@media (max-width: 768px) {
  .home-content-box {
    padding: 4rem 0;
  }
  
  .container {
    padding: 0 1.5rem;
  }
  
  .content-item {
    margin-bottom: 6rem;
  }
  
  .content-wrapper {
    flex-direction: column !important;
    gap: 2.5rem;
    text-align: center;
  }
  
  .image-container {
    flex: none;
    width: 100%;
    max-width: 500px;
    margin: 0 auto;
  }
  
  .content-image {
    height: 250px;
  }
  
  .text-content {
    padding: 1rem 0;
  }
  
  .content-title {
    font-size: 2rem;
    margin-bottom: 1.2rem;
    line-height: 1.3;
  }
  
  .content-description {
    font-size: 1rem;
    text-align: left;
    line-height: 1.7;
    max-width: 90%;
    margin: 0 auto;
  }
}

@media (max-width: 600px) {
  .home-content-box {
    padding: 3.5rem 0;
  }
  
  .container {
    padding: 0 1.2rem;
  }
  
  .content-item {
    margin-bottom: 5rem;
  }
  
  .content-wrapper {
    gap: 2rem;
  }
  
  .content-image {
    height: 220px;
  }
  
  .content-title {
    font-size: 1.8rem;
    margin-bottom: 1rem;
  }
  
  .content-description {
    font-size: 0.95rem;
    max-width: 95%;
  }
}

@media (max-width: 480px) {
  .home-content-box {
    padding: 3rem 0;
  }
  
  .container {
    padding: 0 1rem;
  }
  
  .content-item {
    margin-bottom: 4rem;
  }
  
  .content-wrapper {
    gap: 1.8rem;
  }
  
  .content-image {
    height: 200px;
  }
  
  .content-title {
    font-size: 1.7rem;
    margin-bottom: 0.8rem;
  }
  
  .content-description {
    font-size: 0.9rem;
    line-height: 1.6;
    max-width: 100%;
  }
}

@media (max-width: 360px) {
  .home-content-box {
    padding: 2.5rem 0;
  }
  
  .container {
    padding: 0 0.8rem;
  }
  
  .content-item {
    margin-bottom: 3.5rem;
  }
  
  .content-wrapper {
    gap: 1.5rem;
  }
  
  .content-image {
    height: 180px;
  }
  
  .content-title {
    font-size: 1.5rem;
    margin-bottom: 0.6rem;
  }
  
  .content-description {
    font-size: 0.85rem;
    line-height: 1.5;
  }
}

/* 强制使用深色模式 - 不受浏览器设置影响 */
.home-content-box {
  background: var(--vp-c-bg-soft);
}

.image-container {
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
}

.image-container:hover {
  box-shadow: 0 30px 60px rgba(0, 0, 0, 0.4);
}
</style>
