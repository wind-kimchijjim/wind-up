// src/main.js
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import './assets/global.css'
import './assets/fonts/fonts.css'


const app = createApp(App)
app.use(createPinia())
app.use(router)

// ✅ localStorage → Pinia 복원
useAuthStore().hydrate()

app.mount('#app')
