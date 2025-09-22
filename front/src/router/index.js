import { createRouter, createWebHistory } from 'vue-router'

import MainPage from '@/views/MainPage.vue'
import ChatBotPage from '@/views/ChatBotPage.vue'
import Mypage from '@/views/Mypage.vue'
import WineListPage from '@/views/WineListPage.vue'
import LoadingPage from '@/views/LoadingPage.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  scrollBehavior(to, from, savedPosition) {
    // 브라우저 뒤로가기 시 이전 스크롤 위치로 복원
    if (savedPosition) {
      return savedPosition
    }
    // 새로운 페이지로 이동 시 맨 위로
    return { top: 0 }
  },
  routes: [
    { path: '/', name: 'MainPage', component: () => import('@/views/MainPage.vue') },
    { path: '/wines/:id', name: 'WineDetail', component: () => import('@/views/WineDetail.vue') },

    // ✅ 로그인/프로필셋업은 네비 숨김
    {
      path: '/login',
      name: 'Login',
      component: () => import('@/views/Login.vue'),
      meta: { hideNavbar: true },
    },
    {
      path: '/profile-setup',
      name: 'ProfileSetup',
      component: () => import('@/views/ProfileSetup.vue'),
      meta: { hideNavbar: true },
    },
    { path: '/chatbot', name: 'ChatBot', component: ChatBotPage },
    {
      path: '/mypage',
      name: 'Mypage',
      component: Mypage,
    },
    {
      path: '/wines',
      name: 'WineListPage',
      component: WineListPage,
    },
    {
      path: '/loading',
      name: 'LoadingPage',
      component: LoadingPage,
    },
  ],
})

export default router
