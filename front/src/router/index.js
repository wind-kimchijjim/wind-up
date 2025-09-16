import { createRouter, createWebHistory } from 'vue-router'

import MainPage from '@/views/MainPage.vue'
import WineListPage from '@/views/WineListPage.vue'
import LoadingPage from '@/views/LoadingPage.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'MainPage',
      component: MainPage,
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
