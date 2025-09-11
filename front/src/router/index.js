import { createRouter, createWebHistory } from 'vue-router'
import MainPage from '@/views/MainPage.vue'
import ChatBotPage from '@/views/ChatBotPage.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'MainPage',
      component: MainPage,
    },
    { path: '/chatbot',
      name: 'ChatBot', 
      component: ChatBotPage },
  ],
})

export default router
