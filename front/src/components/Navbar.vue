<template>
  <nav class="navbar">
    <div class="container">
      <!-- 로고 -->
      <router-link to="/" class="logo" aria-label="WindUp Home">
        <img :src="logo" alt="WindUp" />
      </router-link>

      <!-- 항상 보이는 도구(검색/챗봇) -->
      <div class="tools">
        <div class="searchbar-wrap">
          <img :src="searchIcon" alt="search" class="search-img" @click="toggleSearch" />
          <transition name="searchbar-fade">
            <form v-if="showSearch" class="searchbar" @submit.prevent="onSearch">
              <input
                ref="searchInput"
                v-model="searchQuery"
                type="text"
                placeholder="와인 검색..."
                class="search-input"
                @blur="hideSearch"
                @keydown.esc="hideSearch"
              />
            </form>
          </transition>
        </div>
      </div>

      <!-- 데스크톱 메뉴 -->
      <ul class="menu desktop">
        <li><router-link to="/">Home</router-link></li>
        <li><router-link to="/ChatBot">Chatbot</router-link></li>
        <li><router-link to="/wines">Wines</router-link></li>
        <li><router-link to="/mypage">Mypage</router-link></li>
        <li><router-link to="/login">Login</router-link></li>
      </ul>

      <!-- 모바일 햄버거 -->
      <button class="hamburger" @click="open = !open" aria-label="toggle menu">
        <span></span><span></span><span></span>
      </button>
    </div>

    <!-- 모바일 드롭다운 메뉴 -->
    <div class="mobile-drawer" v-show="open">
      <ul class="menu mobile">
        <li><router-link to="/" @click.native="open=false">Home</router-link></li>
        <li><router-link to="/Chatbot" @click.native="open=false">ChatBot</router-link></li>        <li><router-link to="/wines" @click.native="open=false">Wines</router-link></li>
        <li><router-link to="/mypage" @click.native="open=false">Mypage</router-link></li>
        <li><router-link to="/login" @click.native="open=false">Login</router-link></li>
      </ul>
    </div>
  </nav>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import logo from '@/assets/screens/wind_up.png'
import searchIcon from '@/assets/메인페이지/새로운_돋보기.png'
import chatIcon from '@/assets/screens/chatbot_icon.png'

const open = ref(false)
const showSearch = ref(false)
const searchQuery = ref('')
const searchInput = ref(null)
const router = useRouter()

function toggleSearch() {
  showSearch.value = !showSearch.value
  if (showSearch.value) {
    nextTick(() => searchInput.value && searchInput.value.focus())
  }
}
function hideSearch() {
  showSearch.value = false
}
function onSearch() {
  if (searchQuery.value.trim()) {
    router.push({ path: '/wines', query: { query: searchQuery.value.trim() } })
    showSearch.value = false
    searchQuery.value = ''
  }
}
</script>

<style scoped>
/* 바탕 */
.navbar {
  position: fixed;
  top: 0;
  left: 0; right: 0;
  width: 100%;
  z-index: 50;
  background-color: rgba(227, 212, 193, 0.5);
  backdrop-filter: blur(6px);
  font-family: 'Cafe24OhsquareAir', sans-serif;
  font-size: 18px
}

/* 내부 컨테이너 */
.container {
  max-width: 1280px;
  width: 100%;
  margin: 0 auto;
  padding: 4px 16px;
  display: grid;
  grid-template-columns: auto 1fr auto; /* 로고 | 공간 | 도구/메뉴/햄버거 */
  align-items: center;
  column-gap: 1rem;
  box-sizing: border-box;
  gap: 4rem;
}

/* 수축 허용 */
:where(.navbar *) { min-width: 0; }

/* 로고 */
.logo { display: flex; align-items: center; line-height: 0; }
.logo img { height: 60px; display: block; transform: translateY(3px); }

/* 항상 보이는 도구 */
.tools {
  display: flex;
  align-items: center;
  gap: 1.25rem;
  justify-self: end;
}
.searchbar-wrap {
  position: relative;
  display: flex;
  align-items: center;
}
.search-img {
  height: 24px;
  cursor: pointer;
  opacity: .9;
  z-index: 2;
}
.searchbar {
  position: absolute;
  right: 0;
  top: 50%;
  transform: translateY(-50%);
  display: flex;
  align-items: center;
  background: #fff;
  border-radius: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
  padding: 0 12px;
  height: 36px;
  min-width: 180px;
  max-width: 240px;
  border: 1.5px solid #e2b97f;
  animation: searchbar-expand 0.2s cubic-bezier(.4,1.6,.6,1) both;
  z-index: 1;
}
.search-input {
  border: none;
  outline: none;
  font-size: 1.08rem;
  background: transparent;
  width: 100%;
  padding: 0 4px;
  color: #222;
}
@keyframes searchbar-expand {
  from { min-width: 36px; opacity: 0; }
  to   { min-width: 180px; opacity: 1; }
}
.searchbar-fade-enter-active, .searchbar-fade-leave-active {
  transition: opacity 0.18s;
}
.searchbar-fade-enter-from, .searchbar-fade-leave-to {
  opacity: 0;
}
.chat-img   { height: 28px; cursor: pointer; }

/* 메뉴 공통 */
.menu {
  display: flex;
  align-items: center;
  gap: 2.5rem;
  list-style: none;
  margin: 0;
  padding: 0;
}
.menu a {
  text-decoration: none;
  color: #1d1d1f;
  font-weight: 500;
  line-height: 1;
}
.menu .router-link-active { color: #7a4a2a; font-weight: 800; }

/* 데스크톱 메뉴: 기본 보임 */
.menu.desktop { justify-self: end; }

/* 모바일 햄버거: 기본 숨김(데스크톱에서) */
.hamburger {
  display: none;
  width: 40px; height: 40px;
  border: 0; background: transparent; cursor: pointer;
  justify-self: end;
}
.hamburger span {
  width: 22px; height: 2px; background: #1d1d1f; display: block; margin: 5px 0;
}

/* 모바일 드로어 (메뉴만 들어감, 도구는 상단에 계속 고정) */
.mobile-drawer {
  display: none; /* 기본은 안 보임, v-show로 토글 */
  background: rgba(248,245,239,.98);
  border-top: 1px solid rgba(0,0,0,.06);
  padding: 10px 16px 14px;
}
.menu.mobile {
  flex-direction: column;
  align-items: flex-end;
  gap: .75rem;
}

/* 반응형 */
@media (max-width: 900px) {
  .menu.desktop { display: none; }    /* 데스크톱 메뉴 숨김 */
  .hamburger { display: block; }      /* 햄버거 표시 */
  .mobile-drawer { display: block; }  /* v-show 제어 대상 */
}



</style>
