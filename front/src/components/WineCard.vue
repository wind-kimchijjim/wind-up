<template>
  <article class="wine-card" :class="{ clickable }" @click="onCardClick">
    <!-- 와인 이미지 -->
    <img :src="wineImage" alt="" class="thumb" loading="lazy" />

    <div class="meta">
      <!-- 타입 pill + 빈티지 -->
      <div class="pill-wrap">
        <div class="pill" :class="pillClass">{{ displayType }}</div>
        <span v-if="vintage" class="vintage">({{ vintage }})</span>
      </div>

      <div class="row name-row">
        <h4 class="name">
          {{ name }}
        </h4>
        <span class="rating">★ {{ displayRating }}</span>
      </div>

      <!-- 국가 정보 -->
      <div class="row country-row" v-if="country">
        <img v-if="countryImage" :src="countryImage" alt="" class="country-flag" />
        <span class="country-text">{{ country.split('(')[0] }}</span>
      </div>

      <!-- 가격 -->
      <div class="row">
        <span class="price" v-if="displayPrice">₩{{ displayPrice }}</span>
      </div>

      <!-- 버튼 -->
      <button
        class="cta"
        type="button"
        @click.stop="goDetail"
      >
        상세 보기
      </button>
    </div>
  </article>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'

const props = defineProps({
  id:         { type: [String, Number], required: true },
  name:       { type: String, required: true },
  type:       { type: String, required: true },
  rating:     { type: Number, default: null },
  price:      { type: Number, default: null },
  imgUrl:     { type: String, default: '' },
  vintage:    { type: String, default: '' },
  clickable:  { type: Boolean, default: false },
  showButton: { type: Boolean, default: true },
})

const emit = defineEmits(['detail', 'click'])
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
const displayType = computed(() => {
  if (/로제|Rosé|Rose/i.test(props.type)) return 'Rose'
  return props.type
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
  if (props.clickable) emit('click', props.id)
}

/* 상세보기 버튼 → 상세 페이지 이동 */
function goDetail() {
  router.push({ name: 'WineDetail', params: { id: props.id } })
}
</script>

<style scoped>
.wine-card {
  min-width: 160px;   /* 👈 카드 폭 줄임 */
  background: #fff;
  border: 1px solid rgba(60,40,40,.08);
  border-radius: 12px;
  box-shadow: 0 2px 6px rgba(0,0,0,.05);
  overflow: hidden;
  transition: transform .12s ease, box-shadow .12s ease;
  text-align: center;
  padding: 10px;

  font-family: 'ONEMobileLight', sans-serif;

  display: flex;
  flex-direction: column;
  height: auto;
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
  height: 110px;  /* 👈 이미지 높이 줄임 */
  object-fit: contain;
  margin: 0 auto 6px;
  display: block;
}

/* meta */
.meta {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  gap: 6px;
  text-align: left;
}

/* pill */
.pill {
  display: inline-block;
  text-align: center;
  width: 80px;
  padding: 5px 0;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
  margin-bottom: 8px;
  color: #fff;
}
.pill-red   { background: #b71c1c; }
.pill-white { background: #ffe7b5; color:#000; }
.pill-spark { background: #0b5c7d; }
.pill-rose  { background: #f1869d; }
.pill-dessert { background: #856e60; }
.pill-fortified { background: #5b2c6f; }
.pill-default { background: #999; }

/* 이름 + 별점 */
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
.rating {
  font-size: 12px;
  color: #f0a500;
  margin-left: 6px;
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

/* 가격 */
.price {
  font-weight: 500;
  font-size: 14px;
  color: #333;
  margin-top: 2px;
  display: inline-block;
}

/* 버튼 */
.cta {
  margin-top: 4px;
  width: 100%;
  padding: 6px 0;
  border: none;
  background: #e0e0e0;
  color: #281e1eff;
  border-radius: 6px;
  cursor: pointer;

  font-family: 'ONEMobileLight', sans-serif;
  font-size: 13px;
  letter-spacing: 0.3px;
}
.pill-wrap {
  display: flex;
  align-items: center;
  gap: 6px; /* pill과 빈티지 간격 */
  margin-bottom: 8px;
}

.vintage {
  font-size: 12px;
  font-weight: 400;
  color: #666;
}

</style>

