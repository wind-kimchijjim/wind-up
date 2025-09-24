import { createRouter, createWebHistory } from 'vue-router'

import MainPage from '@/views/MainPage.vue'
import ChatBotPage from '@/views/ChatBotPage.vue'
import Mypage from '@/views/Mypage.vue'
import WineListPage from '@/views/WineListPage.vue'
import LoadingPage from '@/views/LoadingPage.vue'
import AuthCallback from '@/views/AuthCallback.vue'
const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  scrollBehavior(to, from, savedPosition) {
    // 브라우저의 뒤로/앞으로 버튼을 사용한 경우 이전 스크롤 위치 유지
    if (savedPosition) {
      return savedPosition
    }
    // 그 외의 경우 페이지 맨 위로 즉시 이동
    return { top: 0 }
  },
  routes: [
    { path: '/', name: 'MainPage', component: () => import('@/views/MainPage.vue') },
    { path: '/wines/:id', name: 'WineDetail', component: () => import('@/views/WineDetail.vue') },
    { path: '/auth/callback', component: AuthCallback },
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
    {
      path: '/popular',
      name: 'popularWines',
      component: () => import('@/views/PopularWinesPage.vue'),
    },
    {
      path: '/recommended',
      name: 'recommendedWines',
      component: () => import('@/views/RecommendedWinesPage.vue'),
    },
  ],
})

export default router
