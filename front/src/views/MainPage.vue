<template>
  <div class="main-page">
    <transition name="fade-slide" mode="out-in">
      <div v-if="page === 1" key="main1" class="main-center-col">
        <div class="main-header-row">
          <div class="main-header-image-col">
            <img src="@/assets/메인페이지/main_test8.png" alt="Main Header" class="header-image" />
          </div>
          <div class="main-header-text-col">
            <h1>완벽한 <span class="wine-highlight">와인</span>을 추천받으세요</h1>
            <p>AI 소믈리에 존 햄과 함께 대화하면서 당신에게 꼭 맞는 와인을 만나보세요.</p>
          </div>
        </div>
        <section class="search-section">
          <div class="search-container">
            <div class="search-input-wrapper">
              <textarea ref="searchInput" v-model="searchText" placeholder="ex) 오늘 저녁 파스타에 어울리는 와인 추천해줘" class="search-input"></textarea>
              <button class="search-icon-btn" @click="onSearchClick">
                <img src="@/assets/메인페이지/새로운_돋보기.png" alt="Search" class="search-icon-inside" />
              </button>
            </div>
          </div>
        </section>
        <section class="tags-section">
          <button class="tag" @click="() => goToLoadingWithMessage('오늘 저녁에 마실 와인 추천해줘')"># 오늘 저녁에 마실 와인 추천해줘</button>
          <button class="tag" @click="() => goToLoadingWithMessage('만찬용 와인 추천해줘')"># 만찬용 와인 추천해줘</button>
          <button class="tag" @click="() => goToLoadingWithMessage('데이트할 때 좋은 와인 추천해줘')"># 데이트할 때 좋은 와인 추천해줘</button>
        </section>
        <div class="mainpage-arrow-down">
          <img src="@/assets/메인페이지/arrow_down.png" alt="아래로" @click="page = 2" />
        </div>
      </div>
      <div v-else-if="page === 2" key="main2" class="main-center-col">
        <section class="wine-section">
          <div class="wine-title-row">
            <img src="@/assets/메인페이지/디오니햄.png" alt="디오니햄" class="dioniham-img" />
            <h1 class="wine-section-title">지금 인기있는 와인</h1>
          </div>
          <div class="wine-card-list">
            <div v-for="(wine, idx) in wineTypesPopular" :key="'popular'+idx" class="wine-card" @click="goToWineDetail(idx+1)">
              <img :src="getWineImage(wine.type)" class="wine-img" />
              <div class="wine-info">
                <div class="wine-type-badge" :class="{red: wine.type==='레드', blue: wine.type==='디저트', yellow: wine.type==='스파클링'}">
                  {{ wine.type }}
                </div>
                <div class="wine-name">{{ wine.name }}</div>
                <div class="wine-price">₩{{ wine.price.toLocaleString() }}</div>
                <div class="wine-rating"><span class="star">★</span> {{ wine.rating }}</div>
              </div>
            </div>
          </div>
        </section>
        <div class="mainpage-arrow-down">
          <img src="@/assets/메인페이지/arrow_down.png" alt="아래로" @click="page = 3" />
        </div>
      </div>
      <div v-else-if="page === 3" key="main3" class="main-center-col">
        <section class="wine-section">
          <div class="wine-title-row">
            <img src="@/assets/메인페이지/디오니햄.png" alt="디오니햄" class="dioniham-img" />
            <h1 class="wine-section-title">이 와인도 마음에 쏙 드실 거 같아요!</h1>
          </div>
          <div class="wine-card-list">
            <div v-for="(wine, idx) in wineTypesSimilar" :key="'similar'+idx" class="wine-card" @click="goToWineDetail(idx+1)">
              <img :src="getWineImage(wine.type)" class="wine-img" />
              <div class="wine-info">
                <div class="wine-type-badge" :class="{red: wine.type==='레드', blue: wine.type==='디저트', yellow: wine.type==='스파클링'}">
                  {{ wine.type }}
                </div>
                <div class="wine-name">{{ wine.name }}</div>
                <div class="wine-price">₩{{ wine.price.toLocaleString() }}</div>
                <div class="wine-rating"><span class="star">★</span> {{ wine.rating }}</div>
              </div>
            </div>
            <!-- 로그인 안내 오버레이 -->
            <div class="login-overlay" @click="goToLogin">로그인 시 사용가능합니다<br>로그인하러 가기</div>
          </div>
        </section>
        <div class="mainpage-arrow-down">
          <img src="@/assets/메인페이지/arrow_down.png" alt="아래로" @click="page = 1" />
        </div>
      </div>
    </transition>
  </div>
</template>

<script>
import { ref, getCurrentInstance } from 'vue'
import redWineImg from '@/assets/와인 목록 페이지/레드와인.png'
import whiteWineImg from '@/assets/와인 목록 페이지/화이트와인.png'
import roseWineImg from '@/assets/와인 목록 페이지/로제와인.png'
import sparklingWineImg from '@/assets/와인 목록 페이지/스파클링와인.png'
import dessertWineImg from '@/assets/와인 목록 페이지/디저트와인.png'
import fortifiedWineImg from '@/assets/와인 목록 페이지/주정강화와인.png'

function getWineImage(type) {
  switch (type) {
    case '레드': return redWineImg
    case '화이트': return whiteWineImg
    case '로제': return roseWineImg
    case '스파클링': return sparklingWineImg
    case '디저트': return dessertWineImg
    case '주정강화': return fortifiedWineImg
    default: return redWineImg
  }
}

const wineTypesPopular = [
  { type: '레드', name: '와인1', price: 32000, rating: '4.3' },
  { type: '디저트', name: '와인2', price: 32000, rating: '4.1' },
  { type: '스파클링', name: '와인3', price: 32000, rating: '4.7' },
  { type: '스파클링', name: '와인4', price: 32000, rating: '4.7' },
  { type: '스파클링', name: '와인5', price: 32000, rating: '4.7' },
]
const wineTypesSimilar = [
  { type: '레드', name: '와인1', price: 32000, rating: '4.3' },
  { type: '디저트', name: '와인2', price: 32000, rating: '4.1' },
  { type: '스파클링', name: '와인3', price: 32000, rating: '4.7' },
  { type: '스파클링', name: '와인4', price: 32000, rating: '4.7' },
  { type: '스파클링', name: '와인5', price: 32000, rating: '4.7' },
]

export default {
  name: "MainPage",
  setup() {
    const page = ref(1)
    const searchText = ref('')
    const searchInput = ref(null)
    
    const { $router } = getCurrentInstance().proxy
    
    const onSearchClick = function() {
      const message = searchText.value.trim()
      if (message) {
        $router.push({ path: '/loading', query: { message } })
      } else {
        $router.push('/loading')
      }
    }
    
    const goToLoadingWithMessage = function(message) {
      $router.push({ path: '/loading', query: { message } })
    }
    
    const goToLoading = function() {
      $router.push('/loading')
    }
    const goToLogin = function() {
      if (typeof window !== 'undefined' && window.location) {
        window.location.href = '/login';
      } else if (this && this.$router) {
        this.$router.push('/login');
      }
    }
    const goToWineDetail = function(n) {
      if (typeof window !== 'undefined' && window.location) {
        window.location.href = `/wine/${n}`;
      } else if (this && this.$router) {
        this.$router.push(`/wine/${n}`);
      }
    }
    return { 
      page, 
      searchText, 
      searchInput,
      onSearchClick, 
      goToLoading, 
      goToLoadingWithMessage,
      goToLogin, 
      goToWineDetail, 
      getWineImage, 
      wineTypesPopular, 
      wineTypesSimilar 
    }
  }
};
</script>

<style scoped src="../styles/MainPage.css"></style>