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
            <div v-if="loading" class="loading">
              추천 와인을 찾고 있어요...
            </div>
            <div v-else-if="wines.length > 0" class="wine-cards-container">
              <WineCard 
                v-for="wine in wines" 
                :key="wine.id"
                :id="wine.id"
                :name="wine.name"
                :type="wine.type"
                :rating="wine.rating"
                :price="wine.price"
                :img-url="wine.imgUrl"
                :vintage="wine.vintage"
                :country="wine.country"
                :clickable="true"
                @click="goToWineDetail"
              />
            </div>
            <div v-else class="message-box" @click="goToWineList">
              아직 추천할 와인이 없어요. 몇 개의 와인에 좋아요를 누르러가기!
            </div>
          </div>
          <div v-else class="message-box" @click="goToLogin">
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
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import axios from 'axios'
import WineCard from '@/components/WineCard.vue'

export default {
  name: 'RecommendedWinesPage',
  components: {
    WineCard
  },
  setup() {
    const router = useRouter()
    const auth = useAuthStore()
    const wines = ref([])
    const loading = ref(false)

    // 로그인 상태 확인
    const isLoggedIn = computed(() => auth.isLoggedIn)

    function goToWineDetail(wineId) {
      router.push({ name: 'WineDetail', params: { id: wineId } })
    }

    function goToLogin() {
      router.push('/login')
    }

    function goToMainPage() {
      router.push({ name: 'MainPage' })
    }

    function goToWineList() {
      router.push('/wines')
    }

    // 추천 와인 데이터 불러오기
    async function fetchRecommendations() {
      if (!isLoggedIn.value) return

      loading.value = true
      try {
        const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8080/api/v1'
        const response = await axios.get(`${API_BASE}/wines/recommendations`, {
          headers: {
            'Authorization': auth.authHeader
          }
        })
        
        console.log('추천 와인 응답:', response.data)
        
        if (response.data && response.data.result && response.data.result.wines) {
          wines.value = response.data.result.wines.map(wine => ({
            id: wine.id,
            name: wine.name,
            type: wine.type,
            price: wine.price,
            rating: wine.expertRating,
            imgUrl: wine.imgUrl,
            vintage: wine.vintage?.toString(),
            country: wine.country
          }))
        } else {
          wines.value = []
        }
      } catch (error) {
        console.error('추천 와인 데이터를 불러오는데 실패했습니다:', error)
        wines.value = []
      } finally {
        loading.value = false
      }
    }

    onMounted(() => {
      fetchRecommendations()
    })

    return {
      wines,
      loading,
      isLoggedIn,
      goToWineDetail,
      goToLogin,
      goToMainPage,
      goToWineList
    }
  }
}
</script>

<style scoped src="@/styles/MainPage.css"></style>

<style scoped>
.wine-cards-container {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: 20px;
  margin: 20px 0;
  justify-items: center;
}

.loading {
  text-align: center;
  padding: 40px 20px;
  font-size: 18px;
  color: #666;
  font-family: 'Cafe24OhsquareAir', sans-serif;
}

.message-box {
  text-align: center;
  padding: 40px 60px;
  font-size: 16px;
  color: #888;
  font-family: 'Cafe24OhsquareAir', sans-serif;
  background: rgba(200, 200, 200, 0.8);
  border-radius: 12px;
  margin: 20px auto;
  max-width: 500px;
  border: 2px solid #999;
  cursor: pointer;
  transition: all 0.3s ease;
}

.message-box:hover {
  background: rgba(180, 180, 180, 0.9);
  border-color: #777;
  color: #666;
}

@media (max-width: 768px) {
  .wine-cards-container {
    grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
    gap: 15px;
    margin: 15px 0;
  }
}
</style>