<template>
  <div class="vertical-content-section">
    <div class="container">
      <div class="vertical-content-grid">
        <div
          v-for="(item, index) in contentItems"
          :key="index"
          class="vertical-content-item"
          :class="{ 'animate-in': visibleItems.has(index) }"
          :style="{ '--animation-delay': `${index * 0.2}s` }"
        >
          <div class="content-card">
            <!-- 图片区域 -->
            <div class="image-container">
              <img :src="item.image" :alt="item.title" class="content-image" />
              <div class="image-overlay"></div>
            </div>
            
            <!-- 内容区域 -->
            <div class="content-body">
              <h3 class="content-title">{{ item.title }}</h3>
              <p class="content-description">{{ item.description }}</p>
              
              <!-- 按钮区域 -->
              <div class="button-container">
                <a :href="item.link" class="content-button">
                  {{ item.buttonText }}
                  <svg class="button-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
                  </svg>
                </a>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

// 定义props
const props = defineProps({
  contentItems: {
    type: Array,
    required: true,
    default: () => []
  }
})

// 响应式状态
const visibleItems = ref(new Set())

// 滚动监听
let observer = null

onMounted(() => {
  // 创建 Intersection Observer
  observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          // 先重置动画状态
          visibleItems.value.clear()
          
          // 等待一小段时间确保重置完成，然后开始动画
          setTimeout(() => {
            // 获取所有卡片元素
            const cards = entry.target.querySelectorAll('.vertical-content-item')
            
            // 依次触发每个卡片的动画，创造从左到右的波浪效果
            cards.forEach((card, index) => {
              setTimeout(() => {
                visibleItems.value.add(index)
              }, index * 250) // 每个卡片延迟250ms，创造更明显的波浪效果
            })
          }, 50) // 短暂延迟确保重置完成
        } else {
          // 当元素离开视口时，重置动画状态，为下次进入做准备
          visibleItems.value.clear()
        }
      })
    },
    {
      threshold: 0.2, // 当20%的内容可见时触发
      rootMargin: '0px 0px -80px 0px' // 提前80px触发动画
    }
  )

  // 观察容器元素
  const container = document.querySelector('.vertical-content-section')
  if (container) {
    observer.observe(container)
  }
})

onUnmounted(() => {
  if (observer) {
    observer.disconnect()
  }
})
</script>

<style scoped>
.vertical-content-section {
  padding: 80px 0;
  background: var(--vp-c-bg);
  position: relative;
  overflow: hidden;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.vertical-content-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
  gap: 30px;
  align-items: start;
}

.vertical-content-item {
  opacity: 0;
  transform: translateX(-60px) translateY(40px) scale(0.95);
  transition: all 1s cubic-bezier(0.25, 0.46, 0.45, 0.94);
  transition-delay: var(--animation-delay, 0s);
}

.vertical-content-item.animate-in {
  opacity: 1;
  transform: translateX(0) translateY(0) scale(1);
}

.content-card {
  background: var(--vp-c-bg-soft);
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
  height: 100%;
  display: flex;
  flex-direction: column;
  border: 1px solid var(--vp-c-border);
}

.content-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
}

.image-container {
  position: relative;
  height: 200px;
  overflow: hidden;
}

.content-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.content-card:hover .content-image {
  transform: scale(1.05);
}

.image-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(
    135deg,
    rgba(0, 0, 0, 0.1) 0%,
    rgba(0, 0, 0, 0.3) 100%
  );
  opacity: 0;
  transition: opacity 0.3s ease;
}

.content-card:hover .image-overlay {
  opacity: 1;
}

.content-body {
  padding: 24px;
  flex: 1;
  display: flex;
  flex-direction: column;
}

.content-title {
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--vp-c-text-1);
  margin: 0 0 16px 0;
  line-height: 1.3;
}

.content-description {
  color: var(--vp-c-text-2);
  line-height: 1.6;
  margin: 0 0 24px 0;
  flex: 1;
  font-size: 0.95rem;
}

.button-container {
  margin-top: auto;
}

.content-button {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 12px 24px;
  background: var(--vp-c-brand-1);
  color: var(--vp-c-bg);
  text-decoration: none;
  border-radius: 8px;
  font-weight: 600;
  font-size: 0.9rem;
  transition: all 0.3s ease;
  border: none;
  cursor: pointer;
  position: relative;
  overflow: hidden;
}

.content-button::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(
    90deg,
    transparent,
    rgba(255, 255, 255, 0.2),
    transparent
  );
  transition: left 0.5s ease;
}

.content-button:hover::before {
  left: 100%;
}

.content-button:hover {
  background: var(--vp-c-brand-2);
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
}

.button-icon {
  width: 16px;
  height: 16px;
  transition: transform 0.3s ease;
}

.content-button:hover .button-icon {
  transform: translateX(4px);
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .vertical-content-section {
    padding: 70px 0;
  }
  
  .vertical-content-grid {
    grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
    gap: 25px;
  }
  
  .content-body {
    padding: 22px;
  }
  
  .content-title {
    font-size: 1.4rem;
  }
  
  .content-description {
    font-size: 0.98rem;
  }
}

@media (max-width: 768px) {
  .vertical-content-section {
    padding: 60px 0;
  }
  
  .container {
    padding: 0 18px;
  }
  
  .vertical-content-grid {
    grid-template-columns: 1fr;
    gap: 25px;
  }
  
  .vertical-content-item {
    transform: translateX(-30px) translateY(30px);
  }
  
  .vertical-content-item.animate-in {
    transform: translateX(0) translateY(0);
  }
  
  .content-body {
    padding: 20px;
  }
  
  .content-title {
    font-size: 1.3rem;
    margin-bottom: 14px;
  }
  
  .content-description {
    font-size: 0.95rem;
    margin-bottom: 20px;
  }
  
  .image-container {
    height: 180px;
  }
  
  .content-button {
    padding: 11px 22px;
    font-size: 0.9rem;
  }
}

@media (max-width: 600px) {
  .vertical-content-section {
    padding: 50px 0;
  }
  
  .container {
    padding: 0 16px;
  }
  
  .vertical-content-grid {
    gap: 22px;
  }
  
  .content-body {
    padding: 18px;
  }
  
  .content-title {
    font-size: 1.25rem;
    margin-bottom: 12px;
  }
  
  .content-description {
    font-size: 0.92rem;
    margin-bottom: 18px;
  }
  
  .image-container {
    height: 170px;
  }
  
  .content-button {
    padding: 10px 20px;
    font-size: 0.88rem;
  }
}

@media (max-width: 480px) {
  .container {
    padding: 0 16px;
  }
  
  .vertical-content-section {
    padding: 40px 0;
  }
  
  .vertical-content-grid {
    gap: 20px;
  }
  
  .content-body {
    padding: 16px;
  }
  
  .content-title {
    font-size: 1.2rem;
    margin-bottom: 10px;
  }
  
  .content-description {
    font-size: 0.9rem;
    margin-bottom: 16px;
    line-height: 1.5;
  }
  
  .image-container {
    height: 160px;
  }
  
  .content-button {
    padding: 10px 20px;
    font-size: 0.85rem;
  }
}

@media (max-width: 360px) {
  .container {
    padding: 0 12px;
  }
  
  .vertical-content-section {
    padding: 35px 0;
  }
  
  .vertical-content-grid {
    gap: 18px;
  }
  
  .content-body {
    padding: 14px;
  }
  
  .content-title {
    font-size: 1.1rem;
    margin-bottom: 8px;
  }
  
  .content-description {
    font-size: 0.85rem;
    margin-bottom: 14px;
    line-height: 1.4;
  }
  
  .image-container {
    height: 150px;
  }
  
  .content-button {
    padding: 9px 18px;
    font-size: 0.8rem;
  }
}

/* 大屏幕优化 */
@media (min-width: 1200px) {
  .vertical-content-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (min-width: 1400px) {
  .vertical-content-grid {
    grid-template-columns: repeat(3, 1fr);
    gap: 40px;
  }
  
  .content-card {
    border-radius: 20px;
  }
  
  .content-body {
    padding: 32px;
  }
  
  .content-title {
    font-size: 1.6rem;
  }
  
  .content-description {
    font-size: 1rem;
  }
}

/* 强制使用深色模式 - 不受浏览器设置影响 */
.content-card {
  background: var(--vp-c-bg-soft);
  border-color: var(--vp-c-border);
}

.content-card:hover {
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.3);
}

.image-overlay {
  background: linear-gradient(
    135deg,
    rgba(0, 0, 0, 0.2) 0%,
    rgba(0, 0, 0, 0.5) 100%
  );
}

/* 增强动画效果 */
.vertical-content-item {
  will-change: transform, opacity;
}

.vertical-content-item.animate-in {
  animation: slideInUp 1s cubic-bezier(0.25, 0.46, 0.45, 0.94) forwards;
}

@keyframes slideInUp {
  0% {
    opacity: 0;
    transform: translateX(-60px) translateY(40px) scale(0.95);
  }
  50% {
    opacity: 0.7;
    transform: translateX(-20px) translateY(20px) scale(0.98);
  }
  100% {
    opacity: 1;
    transform: translateX(0) translateY(0) scale(1);
  }
}

/* 为每个卡片添加不同的动画延迟 */
.vertical-content-item:nth-child(1) {
  --animation-delay: 0s;
}

.vertical-content-item:nth-child(2) {
  --animation-delay: 0.2s;
}

.vertical-content-item:nth-child(3) {
  --animation-delay: 0.4s;
}

.vertical-content-item:nth-child(4) {
  --animation-delay: 0.6s;
}

.vertical-content-item:nth-child(5) {
  --animation-delay: 0.8s;
}

.vertical-content-item:nth-child(6) {
  --animation-delay: 1s;
}

/* 动画优化 */
@media (prefers-reduced-motion: reduce) {
  .vertical-content-item {
    transition: opacity 0.3s ease;
    transform: none;
    animation: none;
  }
  
  .vertical-content-item.animate-in {
    transform: none;
    animation: none;
  }
  
  .content-card:hover {
    transform: none;
  }
  
  .content-button:hover {
    transform: none;
  }
}
</style>
