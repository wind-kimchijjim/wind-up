<template>
  <article class="wine-card" :class="{ clickable }" @click="onCardClick">
    <!-- 와인 이미지 -->
    <img :src="wineImage" alt="" class="thumb" loading="lazy" />

    <div class="meta">
      <!-- 타입 pill -->
      <div class="pill" :class="pillClass">{{ type }}</div>

      <!-- 이름 + 별점 -->
      <div class="row name-row">
        <h4 class="name">{{ name }}</h4>
        <span class="rating">★ {{ displayRating }}</span>
      </div>

      <!-- 가격 -->
      <div class="row">
        <span class="price" v-if="displayPrice">₩{{ displayPrice }}</span>
      </div>

      <!-- 버튼 -->
      <button
        class="cta"
        type="button"
        @click.stop="emit('detail', id)"
      >
        상세 보기
      </button>
    </div>
  </article>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  id:         { type: [String, Number], required: true },
  name:       { type: String, required: true },
  type:       { type: String, required: true },
  rating:     { type: Number, default: null },
  price:      { type: Number, default: null },
  imgUrl:   { type: String, default: '' },   // 👈 백엔드에서 내려주는 이미지 URL
  clickable:  { type: Boolean, default: false },
  showButton: { type: Boolean, default: true },
})

const emit = defineEmits(['detail', 'click'])

/* pill 색상 매핑 (한글 + 영어 대응) */
const pillClass = computed(() => {
  if (/레드|Red/i.test(props.type)) return 'pill-red'
  if (/화이트|White/i.test(props.type)) return 'pill-white'
  if (/스파클링|Sparkling/i.test(props.type)) return 'pill-spark'
  if (/로제|Rose/i.test(props.type)) return 'pill-rose'
  if (/디저트|Dessert/i.test(props.type)) return 'pill-dessert'
  if (/주정강화|Fortified/i.test(props.type)) return 'pill-fortified'
  return 'pill-default'
})

/* 타입별 기본 이미지 (assets) */
const fallbackImages = {
  '레드': new URL('@/assets/와인 목록 페이지/레드와인.png', import.meta.url).href,
  'Red': new URL('@/assets/와인 목록 페이지/레드와인.png', import.meta.url).href,

  '화이트': new URL('@/assets/와인 목록 페이지/화이트와인.png', import.meta.url).href,
  'White': new URL('@/assets/와인 목록 페이지/화이트와인.png', import.meta.url).href,

  '로제': new URL('@/assets/와인 목록 페이지/로제와인.png', import.meta.url).href,
  'Rose': new URL('@/assets/와인 목록 페이지/로제와인.png', import.meta.url).href,

  '스파클링': new URL('@/assets/와인 목록 페이지/스파클링와인.png', import.meta.url).href,
  'Sparkling': new URL('@/assets/와인 목록 페이지/스파클링와인.png', import.meta.url).href,

  '디저트': new URL('@/assets/와인 목록 페이지/디저트와인.png', import.meta.url).href,
  'Dessert': new URL('@/assets/와인 목록 페이지/디저트와인.png', import.meta.url).href,

  '주정강화': new URL('@/assets/와인 목록 페이지/주정강화와인.png', import.meta.url).href,
  'Fortified': new URL('@/assets/와인 목록 페이지/주정강화와인.png', import.meta.url).href,
}

/* 최종 이미지 선택 */
const wineImage = computed(() => {
  if (props.imageUrl && props.imageUrl.trim() !== '') {
    return props.imageUrl   // 백엔드 이미지 우선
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

function onCardClick() {
  if (props.clickable) emit('click', props.id)
}
</script>

<style scoped>
.wine-card {
  min-width: 200px;
  background: #fff;
  border: 1px solid rgba(60,40,40,.08);
  border-radius: 12px;
  box-shadow: 0 2px 6px rgba(0,0,0,.05);
  overflow: hidden;
  transition: transform .12s ease, box-shadow .12s ease;
  text-align: center;
  padding: 16px;  /* 카드 여백 넉넉히 */

  font-family: 'ONEMobileLight', sans-serif;

  display: flex;
  flex-direction: column;
  height: 100%;
  gap: 10px; /* 내부 요소 간격 */
}

.wine-card.clickable:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 14px rgba(0,0,0,.08);
  cursor: pointer;
}

/* 병 이미지 */
.thumb {
  width: 100%;
  height: 150px;  /* 조금 키움 */
  object-fit: contain;
  margin: 0 auto 8px; /* 이미지 아래 간격 */
  display: block;
}

/* meta */
.meta {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  gap: 6px; /* 내부 간격 */
  text-align: left;
}

/* pill */
.pill {
  display: inline-block;
  text-align: center;
  width: 80px;           /* 👈 버튼 크기 고정 */
  padding: 5px 0;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
  margin-bottom: 8px;
  color: #fff;
}
.pill-red   { background: #b71c1c; }
.pill-white { background: #f3c96b; color:#000; }
.pill-spark { background: #0b5c7d; }
.pill-rose  { background: #d46a9e; }
.pill-dessert { background: #a25b00; }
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
  max-width: 130px;          /* 이름 길이 제한 */
}
.rating {
  font-size: 12px;
  color: #f0a500;
  margin-left: 6px;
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
  margin-top: auto;
  width: 100%;
  padding: 6px 0;   /* 버튼 높이 줄임 */
  border: none;
  background: #e0e0e0;
  color: #281e1eff;
  border-radius: 6px;
  cursor: pointer;

  font-family: 'ONEMobileLight', sans-serif;
  font-size: 13px;  
  letter-spacing: 0.3px;
}
</style>
