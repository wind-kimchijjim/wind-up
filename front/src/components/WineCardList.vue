<template>
  <div class="wine-card" @click="goToDetail">
    <img :src="wine.image" class="wine-img" />
    <div class="wine-info">
      <div class="wine-type-abv-row">
        <span class="wine-type" :class="wine.type">{{ wine.type }}</span>
        <span class="wine-abv-badge">도수 {{ wine.abv }}%</span>
      </div>

      <!-- ★ CHANGED: 이름에 RouterLink -->
      <h4 class="wine-name-row">
        <span class="name-flex">
          <RouterLink :to="`/wines/${wine.id}`" class="name-link">
            {{ wine.name }}
          </RouterLink>
          <span v-if="wine.vintage" class="wine-vintage"> ({{ wine.vintage }})</span>
        </span>
      </h4>

      <div class="wine-price">₩{{ wine.price.toLocaleString() }}</div>

      <div class="wine-country">
        <img v-if="countryImage" :src="countryImage" alt="" class="country-flag" />
        <span v-else-if="wine.flag" class="flag">{{ wine.flag }}</span>
        <span class="country-text">{{ wine.country }}</span>
      </div>

      <div class="wine-rating">
        <span class="rating-num">{{ wine.rating }}</span>
        <span class="stars">
          <span
            v-for="n in 5"
            :key="n"
            :style="{ color: n <= Math.round(wine.rating) ? '#d94a4a' : '#e2b97f' }"
          >★</span>
        </span>
      </div>
    </div>

    <button class="like-btn" :class="{ liked: liked }" @click="toggleLike" aria-label="관심상품">
      <span v-if="liked" style="position: relative; top: -2px;">❤️</span>
      <span v-else style="font-weight:bold; font-size:1.5rem;">♡</span>
    </button>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getCountryImagePath } from '@/utils/countryUtils.js'
import { likeWine, unlikeWine } from '@/services/wineLikeService.js'

const props = defineProps({
  wine: Object
})

const emit = defineEmits(['likeChanged'])

const router = useRouter()
const liked = ref(false)

// 초기 좋아요 상태 설정
onMounted(() => {
  if (props.wine?.liked !== undefined) {
    liked.value = props.wine.liked
  }
})

async function toggleLike(event) {
  event.stopPropagation() // 카드 클릭 이벤트 방지
  
  try {
    const token = localStorage.getItem('accessToken')
    if (!token) {
      alert('로그인이 필요합니다.')
      return
    }

    const newLikedState = !liked.value
    
    if (newLikedState) {
      await likeWine(props.wine.id)
    } else {
      await unlikeWine(props.wine.id)
    }
    
    liked.value = newLikedState
    
    // 부모 컴포넌트에 좋아요 상태 변경 알림
    emit('likeChanged', {
      wineId: props.wine.id,
      liked: newLikedState
    })
    
  } catch (error) {
    console.error('좋아요 처리 실패:', error)
    if (error.message === '로그인이 필요합니다.') {
      alert('로그인이 필요합니다.')
    } else {
      alert('좋아요 처리에 실패했습니다.')
    }
  }
}

function goToDetail() {
  if (props.wine?.id) {
    router.push(`/wines/${props.wine.id}`)
  }
}

// 국기 이미지 경로 계산
const countryImage = computed(() => {
  // 이미지를 위해서는 원본 영어 국가명 사용, 없으면 현재 국가명 사용
  const countryForImage = props.wine?.originalCountry || props.wine?.country;
  if (!countryForImage) return null;
  
  const imagePath = getCountryImagePath(countryForImage);
  return imagePath;
})
</script>

<style scoped>
.wine-card {
  display: flex;
  align-items: center;
  background: #fdf8f1;
  border: 2.5px solid #cdbb9b;
  border-radius: 20px;
  padding-top: 2.4rem !important;
  padding-bottom: 2.1rem !important;
  box-shadow: none;
  position: relative;
  margin-bottom: 24px;
  min-width: 600px;
  min-height: unset;
  justify-content: flex-start;
  gap: 18px;
  cursor: pointer;
}

/* ★ CHANGED: 링크 래퍼 스타일(이미지) */
.img-link { display: inline-block; line-height: 0; }

.wine-img {
  width: 110px;
  height: 200px;
  object-fit: contain;
  margin-right: 40px;
  cursor: pointer; /* ★ CHANGED: 클릭 커서 */
}

.wine-info { flex: 1; }

.wine-type,
.wine-abv-badge {
  font-family: 'ONEMobileOTFRegular', sans-serif;
  font-weight: 500;
  height: 32px;
  display: inline-flex;
  align-items: center;
  border-radius: 999px;
  font-size: 1.13rem;
  font-weight: 700;
  padding-left: 28px;
  padding-right: 28px;
  padding-top: 6px;
  padding-bottom: 0;
  box-sizing: border-box;
}

.wine-type {
  margin-top: -10px;
  margin-bottom: 20px;
  color: #fff;
  background: #e2b97f;
  letter-spacing: -1px;
}
.wine-type.레드 { background: #b71c1c; color: #fff; }
.wine-type.화이트 { background: #fffcef; color: #222; border: 1.5px solid #eee; }
.wine-type.로제 { background: #f1869d; color: #fff; }
.wine-type.스파클링 { background: #0b5c7d; color: #fff; }
.wine-type.디저트 { background: #856e60; color: #fff; }
.wine-type.주정강화 { background: #5b2c6f; color: #fff; }

.wine-abv-badge {
  background: #e5e6e9;
  color: #222;
  font-family: 'ONEMobileOTFRegular', sans-serif;
  font-weight: 500;
  font-size: 1.1rem;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: 32px;
  border-radius: 20px;
  margin-left: 10px;
  padding-left: 16px;
  padding-right: 16px;
  padding-top: 6px;
  box-sizing: border-box;
}

/* ★ CHANGED: 이름 링크 기본/호버 스타일 */
.wine-name-row {
  margin: 0.2rem 0 0.2rem 0;
  font-family: 'Cafe24Classictype', serif;
}
.name-flex {
  display: flex;
  flex-direction: row;
  align-items: center;
  min-width: 0;
}
.name-link {
  font-size: 1.8rem;
  font-weight: normal;
  color: #151515;
  text-decoration: none;
  display: inline-block;
  max-width: 410px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  vertical-align: middle;
}
.name-link:hover { text-decoration: none; }
.wine-vintage {
  font-size: 1.2rem;
  color: #888;
  font-family: 'ONEMobileOTFRegular', sans-serif;
  margin-left: 6px;
  flex-shrink: 0;
  vertical-align: middle;
  margin-top: 0.4em;
}

.wine-price {
  font-size: 1.4rem;
  margin: 4px 0 18px 0;
  color: #222;
  font-weight: 500;
  
}

.wine-country {
  font-size: 1.1rem;
  color: #222;
  margin-top: 0.5rem;
  margin-bottom: 2px;
  display: flex;
  align-items: center;
  gap: 10px;
  font-family: 'ONEMobileOTFRegular', sans-serif;
  font-weight: 500;
  height: 24px; /* 고정 높이로 정확한 중앙 정렬 */
}
.wine-country .flag {
  font-size: 1.2rem;
}
.wine-country .country-flag {
  width: 28px;
  height: 20px;
  object-fit: cover;
  border-radius: 3px;
  border: 1px solid rgba(0,0,0,0.1);
  flex-shrink: 0; /* 이미지 크기 고정 */
}
.wine-country .country-text {
  font-size: 1.3rem;
  line-height: 2;
  margin: 0;
  padding: 0;
  flex-grow: 1;
  display: flex;
  align-items: center;
  height: 20px; /* 국기 이미지와 같은 높이 */
  margin-top: 5px; /* 텍스트를 살짝 아래로 */
}
.wine-type-abv-row {
  display: flex;
  align-items: baseline;
  gap: 8px;
  margin-bottom: 4px;
  margin-top: -8px;
}

.wine-rating {
  position: absolute;
  top: 150px;
  right: 70px;
  font-size: 1.5rem;
  color: #b94a4a;
  display: flex;
  align-items: center;
  gap: 10px;
  background: transparent;
}
.wine-rating .rating-num {
  font-size: 1.7rem;
  font-weight: bold;
  color: #b94a4a;
}
.stars { font-size: 1.3rem; letter-spacing: 1px; }

.like-btn {
  position: absolute;
  top: 25px;
  right: 32px;
  background: none;
  border: 2.5px solid #cdbb9b;
  border-radius: 0;
  font-size: 1.7rem;
  color: #b6a48a;
  cursor: pointer;
  width: 45px;
  height: 45px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.2s;
}
</style>
