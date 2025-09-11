<template>
  <div class="wine-card">
    <img :src="wine.image" class="wine-img" />
    <div class="wine-info">
      <span class="wine-type" :class="wine.type">{{ wine.type }}</span>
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
  padding: 32px 40px;
  box-shadow: none;
  position: relative;
  margin-bottom: 24px;
  min-width: 420px;
}
.wine-img {
  width: 110px;
  height: 210px;
  object-fit: contain;
  margin-right: 40px;
}
.wine-info {
  flex: 1;
}
.wine-type {
  display: inline-block;
  font-size: 1.05rem;
  padding: 4px 18px;
  border-radius: 12px;
  margin-bottom: 10px;
  color: #fff;
  background: #e2b97f;
  font-weight: 600;
}
.wine-type.레드 { background: #b94a4a; }
.wine-type.화이트 { background: #e2b97f; color: #7c5e3b; }
.wine-type.로제 { background: #e2b9c6; color: #7c5e3b; }
.wine-name {
  font-size: 1.8rem;
  font-weight: bold;
  margin: 0 0 8px 0;
  font-family: 'Cafe24Classictype', serif;
}
.wine-price {
  font-size: 1.4rem;
  margin: 8px 0 4px 0;
  color: #222;
  font-weight: 500;
}
.wine-country {
  font-size: 1.3rem;
  color: #222;
  margin-top: 1.1rem;
  margin-bottom: 7px;
  display: flex;
  align-items: center;
  gap: 6px;
}
.wine-country .flag {
  font-size: 1.2rem;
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

</style>
