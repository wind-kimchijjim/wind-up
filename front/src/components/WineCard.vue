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
        @click.stop="emit('detail', id)"
      >
        상세 보기
      </button>
    </div>
  </article>
</template>

<script setup>
import { computed } from 'vue'
import wine2 from '@/assets/마이페이지/와인2.png'
import { getCountryImagePath } from '@/utils/countryUtils.js'

const props = defineProps({
  id:         { type: [String, Number], required: true },
  name:       { type: String, required: true },
  type:       { type: String, required: true },  // '레드' | '화이트' | ...
  country:    { type: String, default: null },   // 나라 정보 추가
  rating:     { type: Number, default: null },
  price:      { type: Number, default: null },
  clickable:  { type: Boolean, default: false },
  showButton: { type: Boolean, default: true },
})

const emit = defineEmits(['detail', 'click'])

/* pill 색상 */
const pillClass = computed(() => {
  if (/레드/i.test(props.type)) return 'pill-red'
  if (/화이트/i.test(props.type)) return 'pill-white'
  if (/스파클링/i.test(props.type)) return 'pill-spark'
  return 'pill-default'
})

/* 이미지 매핑 */
const wineImage = computed(() => wine2)

/* 국기 이미지 */
const countryImage = computed(() => {
  return props.country ? getCountryImagePath(props.country) : null
})

/* 별점/가격 표시 */
const displayRating = computed(() =>
  props.rating != null ? props.rating.toFixed(1) : '–'
)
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
  padding: 12px;

  font-family: 'ONEMobileLight', sans-serif;
}
.wine-card.clickable:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 14px rgba(0,0,0,.08);
  cursor: pointer;
}

/* 병 이미지 */
.thumb {
  width: 100%;
  height: 140px;
  object-fit: contain;
  margin: 0 auto;
  display: block;
}

/* meta */
.meta {
  margin-top: 10px;
  text-align: left;   /* 전체 왼쪽 정렬 */
}

/* pill */
.pill {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 500;
  margin-top: 10px;
  margin-bottom: 10px;
  color: #fff;
}
.pill-red   { background: #b71c1c; }
.pill-white { background: #f3c96b; color:#000; }
.pill-spark { background: #0b5c7d; }

/* 이름 + 별점 한 줄 */
.name-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.name {
  margin: 0;
  font-size: 16px;
  font-weight: 500;
  color: #111;
}
.rating {
  font-size: 13px;
  color: #f0a500;
  margin-left: 8px;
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
  margin-top: 4px;
  display: inline-block;
}

/* 버튼 */
.cta {
  width: 100%;
  margin-top: 10px;
  padding: 8px 0;
  border: none;
  background: #d8d8d898;
  color: #281e1eff;
  border-radius: 8px;
  cursor: pointer;

  font-family: 'ONEMobileLight', sans-serif;
  font-size: 14Spx;   /* 크기 조정 */
  letter-spacing: 0.5px; /* 자간 살짝 */
}
</style>
