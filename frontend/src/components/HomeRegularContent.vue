<template>
  <div class="home-regular-content">
    <!-- 肝脏保护疗法段落 -->
    <div class="content-section" ref="therapyTextRef">
      <div class="text-content" :class="{ 'animate': isVisible }">
        <div class="text-wrapper">
          <div class="paragraph">
            <p class="paragraph-text">Liver-protective therapy delays the progression of liver cirrhosis through mechanisms such as antioxidation, anti-inflammation, and the promotion of hepatocyte repair. S-adenosyl-L-methionine (SAM) is a common liver supplement and serves as an important adjunctive therapy.</p>
          </div>
        </div>
      </div>
    </div>
    <img src="https://static.igem.wiki/teams/5789/homepage/regularhomecontent.avif" alt="">
    
    <!-- 临床实践限制段落 -->
    <div class="content-section" ref="limitationsTextRef">
      <div class="text-content" :class="{ 'animate': isVisible }">
        <div class="text-wrapper">
          <div class="paragraph">
            <p class="paragraph-text">The clinical practice has confirmed that exogenous SAM supplementation can, to some extent, delay the progression of liver disease. However, existing supplementation therapies still have significant limitations.</p>
          </div>
        </div>
      </div>
    </div>
    <img 
      src="https://static.igem.wiki/teams/5789/home/new-image-3.avif"
      alt="problem-fot-direct-administration-of-same"
      class="content-image single-image"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'

// 图片数据
const imageList = [
  {
    src: 'https://static.igem.wiki/teams/5789/home/1-chemical-structure-of-same.webp',
    alt: 'chemical-structure',
  },
  {
    src: 'https://static.igem.wiki/teams/5789/home/2-package-of-same-homepage.webp',
    alt: 'package-of-same',
  }
]

// 响应式状态
const isVisible = ref(false)

// 滚动处理
const handleScroll = () => {
  // 确保在客户端环境中执行
  if (typeof window === 'undefined' || typeof document === 'undefined') {
    return
  }
  
  const windowHeight = window.innerHeight
  
  // 检查元素是否进入视口
  const elements = document.querySelectorAll('.content-section')
  elements.forEach(element => {
    const rect = element.getBoundingClientRect()
    if (rect.top < windowHeight * 0.8 && rect.bottom > 0) {
      isVisible.value = true
    }
  })
}

onMounted(() => {
  // 确保在客户端环境中执行
  if (typeof window === 'undefined') {
    return
  }
  
  window.addEventListener('scroll', handleScroll)
  // 初始检查
  setTimeout(() => {
    isVisible.value = true
  }, 100)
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
/* 确保所有元素使用border-box */
.home-regular-content *,
.home-regular-content *::before,
.home-regular-content *::after {
  box-sizing: border-box;
}

.home-regular-content {
  width: 100%;
  max-width: 900px;
  margin: 0 auto;
  padding: 2rem 1rem;
  display: flex;
  flex-direction: column;
  gap: 3rem;
}

/* ==================== 内容段落样式 ==================== */
.content-section {
  width: 100%;
  display: flex;
  justify-content: center;
}

.text-content {
  width: 100%;
  max-width: 900px;
  margin: 0 auto;
  opacity: 0;
  transform: translateY(30px);
  transition: all 0.8s cubic-bezier(0.25, 0.46, 0.45, 0.94);
}

.text-content.animate {
  opacity: 1;
  transform: translateY(0);
}

.text-wrapper {
  position: relative;
}

.paragraph {
  margin-bottom: 0;
  opacity: 0;
  transform: translateY(20px);
  transition: all 0.6s cubic-bezier(0.25, 0.46, 0.45, 0.94);
}

.text-content.animate .paragraph {
  opacity: 1;
  transform: translateY(0);
}

.paragraph-text {
  margin: 0;
  line-height: 1.8;
  color: var(--vp-c-text-1);
  font-size: 1.2rem;
  text-align: left;
  position: relative;
}

/* ==================== 响应式设计 ==================== */
@media (max-width: 1024px) {
  .home-regular-content {
    padding: 1.5rem 1rem;
    gap: 2.5rem;
  }
  
  .image-grid {
    gap: 1rem;
    flex-wrap: nowrap;
  }
  
}

@media (max-width: 768px) {
  .home-regular-content {
    padding: 1rem 0.8rem;
    gap: 2rem;
  }
  
  .paragraph-text {
    font-size: 1.1rem;
    line-height: 1.7;
  }
  
  
  .image-wrapper {
    height: 300px;
  }
  
  .content-image {
    height: 100%;
    object-fit: contain;
    object-position: center;
  }
  
  .content-image.single-image {
    height: auto;
    max-height: 400px;
  }
}

@media (max-width: 480px) {
  .home-regular-content {
    padding: 0.8rem 0.6rem;
    gap: 1.5rem;
  }
  
  .paragraph-text {
    font-size: 1rem;
    line-height: 1.6;
  }
}

/* ==================== 深色模式样式 ==================== */
.dark .paragraph-text {
  color: var(--vp-c-text-1);
}

/* ==================== 减少动画模式 ==================== */
@media (prefers-reduced-motion: reduce) {
  .text-content {
    opacity: 1;
    transform: translateY(0);
    transition: none;
  }
  
  .paragraph {
    opacity: 1;
    transform: translateY(0);
    transition: none;
  }
}
</style>
