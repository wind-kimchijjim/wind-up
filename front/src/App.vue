<!-- src/App.vue -->
<template>
  <div>
    <Navbar v-if="!$route.meta.hideNavbar" />
    <router-view />
  </div>
</template>

<script setup>
import Navbar from '@/components/Navbar.vue'
</script>
