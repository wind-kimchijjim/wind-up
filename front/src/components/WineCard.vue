<template>
  <div class="wine-card">
    <img :src="wine.image" class="wine-img" />
    <div class="wine-info">
      <div class="wine-type-abv-row">
        <span class="wine-type" :class="wine.type">{{ wine.type }}</span>
        <span class="wine-abv-badge">도수 {{ wine.abv }}%</span>
      </div>
      <h4 class="wine-name">{{ wine.name }}</h4>
      <div class="wine-price">₩{{ wine.price.toLocaleString() }}</div>
      <div class="wine-country">
        <span v-if="wine.flag" class="flag">{{ wine.flag }}</span>
        {{ wine.country }}
      </div>
      <div class="wine-rating">
        <span class="rating-num">{{ wine.rating }}</span>
        <span class="stars">
          <span v-for="n in 5" :key="n" :style="{color: n <= Math.round(wine.rating) ? '#d94a4a' : '#e2b97f'}">★</span>
        </span>
      </div>
    </div>
    <button class="like-btn" :class="{liked: liked}" @click="toggleLike">
  <span v-if="liked" style="position: relative; top: -2px;">❤️</span>
  <span v-else style="font-weight:bold; font-size:1.5rem;">♡</span>
    </button>
  </div>
</template>

<script setup>
const props = defineProps({
  wine: Object
})
import { ref } from 'vue'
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
  min-width: 420px;
  min-height: unset;
  justify-content: flex-start;
  gap: 18px;
}
.wine-img {
  width: 110px;
  height: 200px;
  object-fit: contain;
  margin-right: 40px;
}
.wine-info {
  flex: 1;
}
.wine-type, .wine-abv-badge {
  height: 32px;
  display: inline-flex;
  align-items: center;
  border-radius: 999px;
  font-size: 1.13rem;
  font-weight: 700;
  padding-left: 28px;
  padding-right: 28px;
  padding-top: 0;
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
  font-weight: 500;
  margin-left: 10px;
  border-radius: 12px !important;
  padding-left: 16px;
  padding-right: 16px;
}
.wine-name {
  font-size: 1.8rem;
  font-weight: bold;
  margin: 0.2rem 0 4px 0;
  font-family: 'Cafe24Classictype', serif;
  margin-top: 0rem;
  margin-bottom: 0.4rem;
}
.wine-price {
  font-size: 1.4rem;
  margin: 4px 0 18px 0;
  color: #222;
  font-weight: 500;
}
.wine-country {
  font-size: 1.3rem;
  color: #222;
  margin-top: 0.5rem;
  margin-bottom: 2px;
  display: flex;
  align-items: center;
  gap: 6px;
}
.wine-country .flag {
  font-size: 1.2rem;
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
.stars {
  font-size: 1.3rem;
  letter-spacing: 1px;
}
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

@media (max-width: 1100px) {
  .wine-card {
    flex-direction: row;
    align-items: center;
    justify-content: flex-start;
    gap: 18px;
    padding: 12px 6px;
  }
  .wine-img {
    margin: 0 0 0 0;
    width: 70px;
    height: 110px;
  }
  .wine-info {
    width: auto;
  }
  .like-btn {
    position: absolute;
    top: 18px;
    right: 18px;
    width: 32px;
    height: 32px;
    font-size: 1.2rem;
  }
}

@media (max-width: 900px) {
  .wine-card {
    flex-direction: column;
    align-items: flex-start;
    padding: 16px 12px;
    min-width: 0;
    width: 100%;
    margin-bottom: 18px;
  }
  .wine-img {
    margin: 0 auto 18px auto;
    display: block;
    width: 90px;
    height: 150px;
  }
  .wine-info {
    width: 100%;
  }
  .wine-type-abv-row {
    margin-top: 0;
    margin-bottom: 8px;
  }
  .wine-name {
    font-size: 1.25rem;
    margin-bottom: 6px;
  }
  .wine-price {
    font-size: 1.1rem;
    margin-bottom: 10px;
  }
  .wine-country {
    font-size: 1.05rem;
    margin-bottom: 6px;
  }
  .wine-rating {
    position: static;
    margin-top: 8px;
    font-size: 1.1rem;
    justify-content: flex-start;
  }
  .like-btn {
    top: 10px;
    right: 10px;
    width: 32px;
    height: 32px;
    font-size: 1.2rem;
  }
}

@media (max-width: 600px) {
  .wine-card {
    padding: 10px 4px;
    border-radius: 12px;
  }
  .wine-img {
    width: 70px;
    height: 110px;
    margin-bottom: 10px;
  }
  .wine-type, .wine-abv-badge {
    height: 26px;
    font-size: 0.98rem;
    padding-left: 12px;
    padding-right: 12px;
  }
  .wine-name {
    font-size: 1.05rem;
  }
  .wine-price {
    font-size: 0.98rem;
  }
  .wine-country {
    font-size: 0.92rem;
  }
  .wine-rating {
    font-size: 0.95rem;
  }
}
</style>
