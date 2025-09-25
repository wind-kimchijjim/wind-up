<template>
  <div class="main-page">
    <div class="main-center-col">
      <section class="wine-section">
        <div class="wine-title-row">
          <img src="@/assets/메인페이지/디오니햄.png" alt="디오니햄" class="dioniham-img" />
          <h1 class="wine-section-title">지금 인기있는 와인</h1>
        </div>
        <div class="wine-card-list">
          <WineCard
            v-for="wine in wines"
            :key="wine.id"
            :id="wine.id"
            :name="wine.name"
            :type="wine.type"
            :rating="wine.rating"
            :price="wine.price"
            :img-url="wine.img_url"
            :vintage="wine.vintage"
            :clickable="true"
            :show-button="false"
            @click="goToWineDetail(wine.id)"
          />
        </div>
        <div class="mainpage-arrow-down" @click="goToRecommendation">
          <img src="@/assets/메인페이지/arrow_down.png" alt="아래로" />
        </div>
      </section>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getPopularWines } from '@/services/wineService'
import WineCard from '@/components/WineCard.vue'

export default {
  name: 'PopularWinesPage',
  components: {
    WineCard
  },
  setup() {
    const router = useRouter()
    const wines = ref([])

    function goToWineDetail(wineId) {
      router.push({ name: 'WineDetail', params: { id: wineId } })
    }

    onMounted(async () => {
      try {
        const popularWines = await getPopularWines()
        console.log('인기 와인 데이터:', popularWines)
        
        if (Array.isArray(popularWines)) {
          wines.value = popularWines.map(wine => ({
            id: wine.id,
            name: wine.name,
            type: wine.type,
            price: wine.price,
            rating: wine.expertRating,
            img_url: wine.imgUrl,
            vintage: wine.vintage?.toString()
          }))
        } else {
          console.error('인기 와인 데이터가 배열 형식이 아닙니다.')
          wines.value = []
        }
      } catch (error) {
        console.error('인기 와인 데이터를 불러오는데 실패했습니다:', error)
        wines.value = []
      }
    })

    function goToRecommendation() {
      router.push({ name: 'recommendedWines' })
    }

    return {
      wines,
      goToWineDetail,
      goToRecommendation
    }
  }
}
</script>

<style scoped>
@import '@/styles/MainPage.css';

.mainpage-arrow-down {
  display: flex;
  justify-content: center;
  align-items: center;
  position: absolute;
  left: 0;
  right: 0;
  bottom: 40px;
  margin-top: 0;
}

.mainpage-arrow-down img {
  width: 80px;
  height: 50px;
  margin-top: 0;
  opacity: 0.92;
  filter: drop-shadow(0 2px 8px rgba(0,0,0,0.10));
  cursor: pointer;
  transition: filter 0.15s;
  animation: arrow-bounce 4.5s infinite cubic-bezier(.68,-0.55,.27,1.55);
}

@keyframes arrow-bounce {
  0% { transform: translateY(0); }
  20% { transform: translateY(10px); }
  40% { transform: translateY(0); }
  60% { transform: translateY(10px); }
  80% { transform: translateY(0); }
  100% { transform: translateY(0); }
}

.mainpage-arrow-down img:hover {
  filter: brightness(0.7) drop-shadow(0 2px 8px rgba(0,0,0,0.10));
}

@keyframes bounce {
  0%, 20%, 50%, 80%, 100% {
    transform: translateY(0);
  }
  40% {
    transform: translateY(-10px);
  }
  60% {
    transform: translateY(-5px);
  }
}

@font-face {
  font-family: 'ONEMobileOTF';
  src: url('@/assets/fonts/ONEMobileOTFRegular.woff') format('woff');
  font-weight: normal;
  font-style: normal;
}

@font-face {
  font-family: 'ONEMobileOTF';
  src: url('@/assets/fonts/ONEMobileOTFBold.woff') format('woff');
  font-weight: bold;
  font-style: normal;
}

.wine-card-list :deep(.wine-card) {
  width: 220px;  /* 기본 280px에서 축소 */
  padding: 12px 18px 4px 18px; /* 상단 12px, 좌우 18px, 하단 4px로 패딩 조정 */
  font-family: 'ONEMobileOTF', sans-serif;
}

.wine-card-list :deep(.name) {
  font-family: 'ONEMobileOTF', sans-serif;
  font-weight: bold;  /* Bold 폰트 적용 */
  max-width: 180px !important;  /* 이름 영역 최대 너비 증가 */
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.wine-card-list :deep(.vintage),
.wine-card-list :deep(.price),
.wine-card-list :deep(.rating),
.wine-card-list :deep(.pill) {
  font-family: 'ONEMobileOTF', sans-serif;
  font-weight: normal;
}

.wine-card-list :deep(.meta) {
  margin-top: 8px;  /* 메타 정보 영역의 상단 마진 축소 */
}

.wine-card-list :deep(.name-row) {
  margin-top: 5px;  /* 와인 이름 행의 상단 마진 증가 */
}

.wine-card-list :deep(.price-row) {
  margin-top: 4px;  /* 가격과 별점 행의 상단 마진 축소 */
  margin-bottom: 0;  /* 하단 마진 제거 */
}

/* 카드 간격 조절 */
.wine-card-list {
  gap: 16px;  /* 기존 24px에서 축소 */
  margin-top: 20px;
}

/* 전체 섹션 너비 조절 */
.wine-section {
  max-width: 1000px;  /* 기존 1200px에서 축소 */
}
</style>