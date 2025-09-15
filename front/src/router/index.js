import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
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
  ],
})

export default router
