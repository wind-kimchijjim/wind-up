import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'

export default defineConfig({
  plugins: [vue(), vueDevTools()],
  resolve: {
    alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) },
  },
  server: {
    port: 5173,
    proxy: {
      // ✅ API만 백엔드로 프록시
      '^/api(/|$)': {
        target: 'http://localhost:8080',
        changeOrigin: true,
        secure: false,
      },

      // ❌ 아래 두 줄은 제거 (지금 플로우에선 필요 없음)
      // '/oauth2': { target: 'http://localhost:8080', changeOrigin: true },
      // '/login':  { target: 'http://localhost:8080', changeOrigin: true },
    },
  },
})
