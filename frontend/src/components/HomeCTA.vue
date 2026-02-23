<template>
  <section class="home-cta-section">
    <div class="cta-container">
      <!-- 装饰性背景元素 -->
      <div class="cta-decoration">
        <div class="decoration-circle circle-1"></div>
        <div class="decoration-circle circle-2"></div>
        <div class="decoration-circle circle-3"></div>
      </div>
      
      <!-- 主要内容 -->
      <div class="cta-content">
        <h2 class="cta-title">Start Explore!</h2>
        <p class="cta-description">
          Learn more noteworthy details about ReguSAMe from our Wiki page.
        </p>
        <button class="cta-button" @click="navigateToDescription">
          <span class="button-text">Explore Now</span>
          <svg class="button-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M5 12H19M19 12L12 5M19 12L12 19" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </button>
      </div>
    </div>
  </section>
</template>

<script setup>
import { useRouter } from 'vitepress'

const router = useRouter()

const navigateToDescription = () => {
  // 直接使用router.push进行路由跳转
  router.push('/pekinghsc/description')
}
</script>

<style scoped>
.home-cta-section {
  height: 50vh;
  min-height: 400px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  position: relative;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  isolation: isolate;
}

.cta-container {
  position: relative;
  z-index: 2;
  text-align: center;
  max-width: 800px;
  padding: 0 2rem;
}

.cta-decoration {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 1;
  pointer-events: none;
}

.decoration-circle {
  position: absolute;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
  animation: float 6s ease-in-out infinite;
}

.circle-1 {
  width: 120px;
  height: 120px;
  top: 10%;
  left: 10%;
  animation-delay: 0s;
}

.circle-2 {
  width: 80px;
  height: 80px;
  top: 60%;
  right: 15%;
  animation-delay: 2s;
}

.circle-3 {
  width: 60px;
  height: 60px;
  bottom: 20%;
  left: 20%;
  animation-delay: 4s;
}

.line-1 {
  width: 200px;
  height: 2px;
  top: 30%;
  left: -200px;
  animation-delay: 1s;
}

.line-2 {
  width: 150px;
  height: 2px;
  bottom: 40%;
  right: -150px;
  animation-delay: 3s;
}

.cta-content {
  position: relative;
  z-index: 3;
}

.cta-title {
  font-size: 3.5rem;
  font-weight: 800;
  color: white;
  margin: 0 0 1.5rem 0;
  text-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
  letter-spacing: -0.02em;
  line-height: 1.1;
}

.cta-description {
  font-size: 1.25rem;
  color: rgba(255, 255, 255, 0.9);
  margin: 0 0 2.5rem 0;
  line-height: 1.6;
  max-width: 600px;
  margin-left: auto;
  margin-right: auto;
  text-shadow: 0 2px 10px rgba(0, 0, 0, 0.2);
}

.cta-button {
  display: inline-flex;
  align-items: center;
  gap: 0.75rem;
  background: white;
  color: #667eea;
  border: none;
  border-radius: 50px;
  padding: 1rem 2rem;
  font-size: 1.125rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
  text-decoration: none;
  position: relative;
  overflow: hidden;
}

.cta-button::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.4), transparent);
  transition: left 0.5s;
}

.cta-button:hover::before {
  left: 100%;
}

.cta-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 35px rgba(0, 0, 0, 0.2);
  background: #f8f9ff;
}

.cta-button:active {
  transform: translateY(0);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.15);
}

.button-text {
  position: relative;
  z-index: 1;
}

.button-icon {
  width: 20px;
  height: 20px;
  transition: transform 0.3s ease;
  position: relative;
  z-index: 1;
}

.cta-button:hover .button-icon {
  transform: translateX(4px);
}

/* 动画关键帧 */
@keyframes float {
  0%, 100% {
    transform: translateY(0px) rotate(0deg);
  }
  50% {
    transform: translateY(-20px) rotate(180deg);
  }
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .home-cta-section {
    height: 45vh;
    min-height: 350px;
  }
  
  .cta-title {
    font-size: 3rem;
  }
  
  .cta-description {
    font-size: 1.2rem;
  }
  
  .cta-button {
    padding: 0.9rem 1.8rem;
    font-size: 1.1rem;
  }
}

@media (max-width: 768px) {
  .home-cta-section {
    height: 40vh;
    min-height: 300px;
  }
  
  .cta-container {
    padding: 0 1.5rem;
  }
  
  .cta-title {
    font-size: 2.5rem;
    margin-bottom: 1.2rem;
  }
  
  .cta-description {
    font-size: 1.1rem;
    margin-bottom: 2rem;
    max-width: 90%;
  }
  
  .cta-button {
    padding: 0.875rem 1.75rem;
    font-size: 1rem;
  }
  
  .decoration-circle {
    opacity: 0.5;
  }
  
  .circle-1 {
    width: 80px;
    height: 80px;
  }
  
  .circle-2 {
    width: 60px;
    height: 60px;
  }
  
  .circle-3 {
    width: 40px;
    height: 40px;
  }
}

@media (max-width: 600px) {
  .home-cta-section {
    height: 35vh;
    min-height: 280px;
  }
  
  .cta-container {
    padding: 0 1.2rem;
  }
  
  .cta-title {
    font-size: 2.2rem;
    margin-bottom: 1rem;
  }
  
  .cta-description {
    font-size: 1.05rem;
    margin-bottom: 1.8rem;
    max-width: 95%;
  }
  
  .cta-button {
    padding: 0.8rem 1.6rem;
    font-size: 0.95rem;
  }
  
  .decoration-circle {
    opacity: 0.3;
  }
  
  .circle-1 {
    width: 70px;
    height: 70px;
  }
  
  .circle-2 {
    width: 50px;
    height: 50px;
  }
  
  .circle-3 {
    width: 35px;
    height: 35px;
  }
}

@media (max-width: 480px) {
  .home-cta-section {
    height: 30vh;
    min-height: 250px;
  }
  
  .cta-container {
    padding: 0 1rem;
  }
  
  .cta-title {
    font-size: 2rem;
    margin-bottom: 0.8rem;
  }
  
  .cta-description {
    font-size: 1rem;
    margin-bottom: 1.5rem;
    max-width: 100%;
  }
  
  .cta-button {
    padding: 0.75rem 1.5rem;
    font-size: 0.9rem;
  }
  
  .decoration-circle {
    opacity: 0.2;
  }
  
  .circle-1 {
    width: 60px;
    height: 60px;
  }
  
  .circle-2 {
    width: 40px;
    height: 40px;
  }
  
  .circle-3 {
    width: 30px;
    height: 30px;
  }
}

@media (max-width: 360px) {
  .home-cta-section {
    height: 28vh;
    min-height: 220px;
  }
  
  .cta-container {
    padding: 0 0.8rem;
  }
  
  .cta-title {
    font-size: 1.8rem;
    margin-bottom: 0.6rem;
  }
  
  .cta-description {
    font-size: 0.95rem;
    margin-bottom: 1.2rem;
    line-height: 1.5;
  }
  
  .cta-button {
    padding: 0.7rem 1.3rem;
    font-size: 0.85rem;
  }
  
  .button-icon {
    width: 16px;
    height: 16px;
  }
  
  .decoration-circle {
    opacity: 0.1;
  }
  
  .circle-1 {
    width: 50px;
    height: 50px;
  }
  
  .circle-2 {
    width: 35px;
    height: 35px;
  }
  
  .circle-3 {
    width: 25px;
    height: 25px;
  }
}
</style>
