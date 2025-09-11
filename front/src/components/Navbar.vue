<template>
  <nav class="navbar">
    <div class="container">
      <!-- 왼쪽: 로고 -->
      <router-link to="/" class="logo">
        <img :src="logo" alt="WindUp" />
      </router-link>

      <!-- 오른쪽: (검색+챗봇) + 메뉴 -->
      <div class="right">
        <!-- 검색 + 챗봇 (서로 40px) -->
        <div class="tools">
          <img :src="searchIcon" alt="search" class="search-img" />
          <router-link to="/chatbot">
            <img :src="chatIcon" alt="chatbot" class="chat-img" title="클릭하고 존 햄과 대화하기" />
          </router-link>
        </div>

        <!-- 메뉴 (각 항목 100px) -->
        <ul class="menu">
          <li><router-link to="/">Home</router-link></li>
          <li><router-link to="/wines">Wines</router-link></li>
          <li><router-link to="/login">Login</router-link></li>
        </ul>
      </div>
    </div>
  </nav>
</template>

<script setup>
import logo from '@/assets/screens/wind_up.png'
import searchIcon from '@/assets/screens/mag_big.png'
import chatIcon from '@/assets/screens/chatbot_icon.png'
</script>

<style scoped>
.navbar {
  background-color: rgba(227, 212, 193, 0.5); 
  backdrop-filter: blur(6px);
}

/* 전체 폭은 유지하되 좌우 여백 최소화 */
.container {
  max-width: 1280px;
  margin: 0 auto;
  padding: 12px 2px;   
  display: flex;
  justify-content: space-between;
  align-items: center;
}

/* 로고를 flex로 감싸서 이미지도 가운데 맞춤 */
.logo {
  display: flex;
  align-items: center;
  line-height: 0; /* 인라인 라인 높이 문제 제거 */
}

.logo img {
  height: 42px;
  display: block; /* baseline 영향 제거 */
  transform: translateY(3px);
}

/* 오른쪽: 챗봇 + 메뉴 */
.right {
  display: flex;
  align-items: center;
  gap: 100px; /* 챗봇 ↔ Home 간격 */
}

/* 검색 + 챗봇 */
.tools {
  display: flex;
  align-items: center;
  gap: 40px; /* 검색 ↔ 챗봇 간격 */
}

/* 메뉴 */
.menu {
  display: flex;
  align-items: center;
  gap: 100px; /* Home ↔ Wines ↔ Login 간격 */
  list-style: none;
  margin: 0;
  padding: 0;
}

.menu a {
  text-decoration: none;
  color: #1d1d1f;
  font-weight: 700;
  line-height: 1; /* 텍스트 세로 여백 줄여서 균형 */
}

.search-img {
  height: 24px;
  cursor: pointer;
  opacity: 0.9;
}

.chat-img {
  height: 28px;
  cursor: pointer;
}
</style>
