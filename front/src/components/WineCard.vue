<template>
  <article class="wine-card" :class="{ clickable }" @click="onCardClick">
    <!-- 와인 이미지 -->
    <img :src="wineImage" alt="" class="thumb" loading="lazy" />

    <div class="meta">
      <!-- 타입 pill -->
      <div class="pill-wrap">
        <div class="pill" :class="pillClass">{{ displayType }}</div>
      </div>

      <!-- AFTER -->
      <div class="row name-row">
        <h4 class="name">{{ name }}</h4>
        <span v-if="hasVintage" class="vintage">({{ displayVintage }})</span>
      </div>

      <!-- 국가 정보 -->
      <div class="row country-row" v-if="country">
        <img v-if="countryImage" :src="countryImage" alt="" class="country-flag" />
        <span class="country-text">{{ country.split('(')[0] }}</span>
      </div>

      <!-- 가격 + 별점 -->
      <div class="row price-row">
        <span class="price" v-if="displayPrice">₩{{ displayPrice }}</span>
        <span class="rating">★ {{ displayRating }}</span>
      </div>

      <!-- 버튼 2개 (상세보기 + 음식추천) -->
      <div class="btn-row" v-if="showButton">
        <button
          class="cta"
          type="button"
          @click.stop="goDetail"
        >
          상세 보기
        </button>
        <button
          class="food-btn"
          type="button"
          @click.stop="requestFoodPairing"
        >
          음식 추천
        </button>
      </div>
    </div>
  </article>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'

// props에 Number도 허용해 주세요 (API가 숫자로 줄 수 있음)
const props = defineProps({
  id:         { type: [String, Number], required: true },
  name:       { type: String, required: true },
  type:       { type: String, required: true },
  rating:     { type: Number, default: null },
  price:      { type: Number, default: null },
  imgUrl:     { type: String, default: '' },
  vintage:    { type: [String, Number], default: null },
  country:    { type: String, default: '' },
  countryImage: { type: String, default: '' },
  clickable:  { type: Boolean, default: false },
  showButton: { type: Boolean, default: true },
})

// 추가: 빈티지 표시용 계산값
 const hasVintage = computed(() => {
   const v = props.vintage
   return !(v === null || v === undefined || String(v).trim() === '')
 })
 const displayVintage = computed(() =>
   hasVintage.value ? String(props.vintage).trim() : ''
 )

const emit = defineEmits(['detail', 'cardClick', 'food-pairing'])
const router = useRouter()

/* pill 색상 매핑 */
const pillClass = computed(() => {
  if (/레드|Red/i.test(props.type)) return 'pill-red'
  if (/화이트|White/i.test(props.type)) return 'pill-white'
  if (/스파클링|Sparkling/i.test(props.type)) return 'pill-spark'
  if (/로제|Rosé|Rose/i.test(props.type)) return 'pill-rose'
  if (/디저트|Dessert/i.test(props.type)) return 'pill-dessert'
  if (/주정강화|Fortified/i.test(props.type)) return 'pill-fortified'
  return 'pill-default'
})

/* 보여줄 type 이름 통일 */
/* 보여줄 type 이름 → 한글 통일 */
const displayType = computed(() => {
  const t = props.type
  if (/레드|Red/i.test(t)) return '레드'
  if (/화이트|White/i.test(t)) return '화이트'
  if (/스파클링|Sparkling/i.test(t)) return '스파클링'
  if (/로제|Rosé|Rose/i.test(t)) return '로제'
  if (/디저트|Dessert/i.test(t)) return '디저트'
  if (/주정강화|Fortified/i.test(t)) return '주정강화'
  return t   // 혹시 매칭 안 되면 props.type 그대로 출력
})

/* 기본 이미지 */
const fallbackImages = {
  '레드': new URL('@/assets/와인 목록 페이지/레드와인.png', import.meta.url).href,
  'Red': new URL('@/assets/와인 목록 페이지/레드와인.png', import.meta.url).href,
  '화이트': new URL('@/assets/와인 목록 페이지/화이트와인.png', import.meta.url).href,
  'White': new URL('@/assets/와인 목록 페이지/화이트와인.png', import.meta.url).href,
  '로제': new URL('@/assets/와인 목록 페이지/로제와인.png', import.meta.url).href,
  'Rose': new URL('@/assets/와인 목록 페이지/로제와인.png', import.meta.url).href,
  'Rosé': new URL('@/assets/와인 목록 페이지/로제와인.png', import.meta.url).href,
  '스파클링': new URL('@/assets/와인 목록 페이지/스파클링와인.png', import.meta.url).href,
  'Sparkling': new URL('@/assets/와인 목록 페이지/스파클링와인.png', import.meta.url).href,
  '디저트': new URL('@/assets/와인 목록 페이지/디저트와인.png', import.meta.url).href,
  'Dessert': new URL('@/assets/와인 목록 페이지/디저트와인.png', import.meta.url).href,
  '주정강화': new URL('@/assets/와인 목록 페이지/주정강화와인.png', import.meta.url).href,
  'Fortified': new URL('@/assets/와인 목록 페이지/주정강화와인.png', import.meta.url).href,
}

const wineImage = computed(() => {
  if (props.imgUrl && props.imgUrl.trim() !== '') {
    return props.imgUrl
  }
  return fallbackImages[props.type] || new URL('@/assets/와인 목록 페이지/햄스터_찐한버전.png', import.meta.url).href
})

/* 별점 표시 */
const displayRating = computed(() =>
  props.rating != null && props.rating > 0 ? props.rating.toFixed(1) : '–'
)

/* 가격 표시 */
const displayPrice = computed(() =>
  props.price != null ? props.price.toLocaleString() : ''
)

/* 카드 클릭 (옵션) */
function onCardClick() {
  if (props.clickable) emit('cardClick', props.id)
}

/* 상세보기 버튼 → 상세 페이지 이동 */
function goDetail() {
  router.push({ name: 'WineDetail', params: { id: props.id } })
}

/* 음식 추천 버튼 클릭 → 부모(ChatBotPage)에 이벤트 전달 */
function requestFoodPairing() {
  emit('food-pairing', props.id)
}
</script>

<style scoped>
.wine-card {
  position: relative;      /* 버튼을 이 안에서 절대 배치 */
  background: #fff;
  border: 1px solid rgba(60,40,40,.08);
  border-radius: 12px;
  box-shadow: 0 2px 6px rgba(0,0,0,.05);
  overflow: hidden;
  text-align: center;
  padding: 15px;
  font-family: 'ONEMobileLight', sans-serif;

  display: flex;
  flex-direction: column;
  height: 240px;          /* 카드 높이 고정 */
  width: 160px;
  gap: 8px;
}

.wine-card.clickable:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 14px rgba(0,0,0,.08);
  cursor: pointer;
}

/* 병 이미지 */
.thumb {
  width: 100%;
  height: 110px;
  object-fit: contain;
  display: block;
  margin: 7px auto 10px;
}

/* meta */
.meta {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 5px;
  text-align: left;
  padding-bottom: 40px;   /* 버튼 들어갈 자리 확보 */
}

/* pill */
.pill {  display: inline-block;
  text-align: center;
  width: 80px;
  padding: 5px 0;
  border-radius: 8px;
  font-size: 14px;
  margin-bottom: 0px;
  font-family: 'ONEMobileLight', sans-serif;
  color: #fff;
}
.pill-red   { background: #b71c1c; }
.pill-white { background: #fffcef; color:#000; }
.pill-spark { background: #0b5c7d; }
.pill-rose  { background: #f1869d; }
.pill-dessert { background: #856e60; }
.pill-fortified { background: #5b2c6f; }
.pill-default { background: #999; }

/* 이름 + 빈티지 */
.name-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.name {
  margin: 0;
  font-size: 15px;
  font-weight: 500;
  color: #111;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 130px;
}
.vintage {
  font-size: 12px;
  font-weight: 400;
  color: #666;
}

/* 국가 정보 */
.country-row {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-top: 6px;
  gap: 8px;
}
.country-flag {
  width: 24px;
  height: 16px;
  object-fit: cover;
  border-radius: 3px;
  border: 1px solid rgba(0,0,0,0.1);
}
.country-text {
  font-size: 12px;
  color: #666;
}

/* 가격 + 별점 */
.price-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 4px;
}
.price {
  font-weight: 500;
  font-size: 14px;
  color: #333;
}
.rating {
  font-size: 12px;
  color: #f0a500;
}

/* 버튼 */
.btn-row {
  position: absolute;
  bottom: 5px;           /* 카드 하단과의 여백 */
  left: 15px;
  right: 15px;
  display: flex;
  gap: 6px;
  margin-bottom: 4px;
}

.cta {
  flex: 5;                /* ✅ 비율 9 */
  padding: 6px 0;
  border: none;
  background: #e0e0e0;
  color: #281e1e;
  border-radius: 6px;
  cursor: pointer;
  font-family: 'ONEMobileLight', sans-serif;
  font-size: 13px;
  letter-spacing: 0.3px;
}

.food-btn {
  flex: 5;                /* ✅ 비율 1 */
  display: flex;
  align-items: center;
  justify-content: center;
  border: none;
  background: #686767;
  color: #eeeeee;
  border-radius: 6px;
  cursor: pointer;
  font-family: 'ONEMobileLight', sans-serif;
  font-size: 13px;
  letter-spacing: 0.3px;       /* 아이콘 크기 */
  padding: 0;              /* 아이콘만 딱 중앙 */
}

.pill-wrap {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 4px;
}
</style>
