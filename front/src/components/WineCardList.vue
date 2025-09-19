<template>
  <div class="wine-card">
    <!-- ★ CHANGED: 이미지에 RouterLink -->
    <RouterLink :to="`/wines/${wine.id}`" class="img-link" aria-label="와인 상세로 이동">
      <img :src="wine.image" class="wine-img" :alt="`${wine.name} bottle`" />
    </RouterLink>

    <div class="wine-info">
      <div class="wine-type-abv-row">
        <span class="wine-type" :class="wine.type">{{ wine.type }}</span>
        <span class="wine-abv-badge">도수 {{ wine.abv }}%</span>
      </div>

      <!-- ★ CHANGED: 이름에 RouterLink -->
      <h4 class="wine-name">
        <RouterLink :to="`/wines/${wine.id}`" class="name-link">
          {{ wine.name }}
        </RouterLink>
      </h4>

      <div class="wine-price">₩{{ wine.price.toLocaleString() }}</div>

      <div class="wine-country">
        <span v-if="wine.flag" class="flag">{{ wine.flag }}</span>
        {{ wine.country }}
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
import { ref } from 'vue'

const props = defineProps({
  wine: { type: Object, required: true }
})

const liked = ref(false)
function toggleLike() {
  liked.value = !liked.value
}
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
.wine-type.레드 { background: #a80000; color: #fff; }
.wine-type.화이트 { background: #fff; color: #222; border: 1.5px solid #eee; }
.wine-type.로제 { background: #ffc6c6; color: #222; }
.wine-type.스파클링 { background: #ffeccc; color: #222; }
.wine-type.디저트 { background: #43a2e4; color: #fff; }
.wine-type.주정강화 { background: #232e7a; color: #fff; }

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
.wine-name { margin: 0.2rem 0 4px 0; font-family: 'Cafe24Classictype', serif; }
.wine-name .name-link {
  font-size: 1.8rem;
  font-weight: normal;
  color: #151515;
  text-decoration: none;
}
.wine-name .name-link:hover { text-decoration: underline; }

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
  gap: 6px;
  font-family: 'ONEMobileOTFRegular', sans-serif;
  font-weight: 500;
}
.wine-country .flag { font-size: 1.2rem; }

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
