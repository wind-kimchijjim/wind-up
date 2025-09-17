<template>
  <div>
    <Navbar v-if="!$route.meta.hideNavbar" />
    <router-view />
  </div>
</template>

<script setup>
import { watch } from 'vue'
import { useRoute } from 'vue-router'
import Navbar from '@/components/Navbar.vue'

const route = useRoute()

// meta.hideNavbar === true (로그인 등)일 때 body 패딩 제거
watch(
  () => route.meta.hideNavbar,
  (hide) => {
    if (hide) {
      document.body.classList.add('no-login-padding')
    } else {
      document.body.classList.remove('no-login-padding')
    }
  },
  { immediate: true }
)
</script>
