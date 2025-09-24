<template>
  <div class="main-page">
    <div class="main-center-col">
      <section class="wine-section">
        <div class="wine-title-row">
          <img src="@/assets/메인페이지/디오니햄.png" alt="디오니햄" class="dioniham-img" />
          <h1 class="wine-section-title">이 와인도 마음에 쏙 드실 거 같아요!</h1>
        </div>
        <div class="wine-card-list">
          <div v-if="isLoggedIn">
            <div v-for="wine in wines" :key="wine.id" class="wine-card" @click="goToWineDetail(wine.id)">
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
          <div v-else class="login-overlay" @click="goToLogin">
            로그인 시 사용가능합니다 👉 로그인하러 가기
          </div>
        </div>
        <div class="mainpage-arrow-down" @click="goToMainPage">
            <img src="@/assets/메인페이지/arrow_down.png" alt="아래로" />
        </div>      
    </section>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import redWineImg from '@/assets/와인 목록 페이지/레드와인.png'
import whiteWineImg from '@/assets/와인 목록 페이지/화이트와인.png'
import roseWineImg from '@/assets/와인 목록 페이지/로제와인.png'
import sparklingWineImg from '@/assets/와인 목록 페이지/스파클링와인.png'
import dessertWineImg from '@/assets/와인 목록 페이지/디저트와인.png'
import fortifiedWineImg from '@/assets/와인 목록 페이지/주정강화와인.png'

export default {
  name: 'RecommendedWinesPage',
  setup() {
    const router = useRouter()
    const wines = ref([])
    const isLoggedIn = ref(false) // TODO: 실제 로그인 상태 확인 로직으로 대체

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

    function goToWineDetail(wineId) {
      router.push({ name: 'WineDetail', params: { id: wineId } })
    }

    function goToLogin() {
      router.push('/login')
    }

    function goToMainPage() {
      router.push({ name: 'MainPage' })
    }

    onMounted(async () => {
      // TODO: 실제 로그인 상태 확인 로직 추가
      // isLoggedIn.value = ...

      if (isLoggedIn.value) {
        try {
          const response = await axios.get('/api/v1/wines/similar')
          wines.value = response.data
        } catch (error) {
          console.error('추천 와인 데이터를 불러오는데 실패했습니다:', error)
        }
      }
    })

    return {
      wines,
      isLoggedIn,
      getWineImage,
      goToWineDetail,
      goToLogin,
      goToMainPage
    }
  }
}
</script>

<style scoped src="@/styles/MainPage.css"></style>