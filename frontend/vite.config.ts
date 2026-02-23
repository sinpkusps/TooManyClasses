import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue()],
  server: {
    // 允许所有 host 访问
    allowedHosts: true,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000', // 把所有 /api 开头的请求转发给本地的 FastAPI
        changeOrigin: true
      }
    }
  }
})
