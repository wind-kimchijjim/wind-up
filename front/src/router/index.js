import { createRouter, createWebHistory } from 'vue-router'
import MainPage from '@/views/MainPage.vue'
import ChatBotPage from '@/views/ChatBotPage.vue'
import Mypage from '@/views/Mypage.vue'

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
      component: ChatBotPage 
    },
    { 
      path: '/mypage',
      name: 'Mypage', 
      component: Mypage 
    },
  ],
})

export default router
