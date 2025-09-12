input[type="range"] {
  -webkit-appearance: none !important;
  -moz-appearance: none !important;
  appearance: none !important;
  background: transparent !important;
  border: none !important;
  outline: none !important;
  box-shadow: none !important;
  color: transparent !important;
}
input[type="range"]::-webkit-slider-thumb {
  -webkit-appearance: none !important;
  appearance: none !important;
  background: #d94a4a !important;
  border: 4px solid #d94a4a !important;
  outline: 2px solid #d94a4a !important;
  box-shadow: 0 2px 6px rgba(0,0,0,0.15) !important;
}
input[type="range"]::-webkit-slider-thumb:after {
  background: #d94a4a !important;
}
input[type="range"]::-moz-range-thumb {
  -moz-appearance: none !important;
  appearance: none !important;
  background: #d94a4a !important;
  border: 4px solid #d94a4a !important;
  outline: 2px solid #d94a4a !important;
  box-shadow: 0 2px 6px rgba(0,0,0,0.15) !important;
}
input[type="range"]::-moz-range-thumb:after {
  background: #d94a4a !important;
}
input[type="range"]::-ms-thumb {
  appearance: none !important;
  background: #d94a4a !important;
  border: 4px solid #d94a4a !important;
  outline: 2px solid #d94a4a !important;
  box-shadow: 0 2px 6px rgba(0,0,0,0.15) !important;
}
input[type="range"]::-ms-thumb:after {
  background: #d94a4a !important;
}
input[type="range"]::-webkit-slider-runnable-track {
  background: #e0e0e0 !important;
}
input[type="range"]::-moz-range-track {
  background: #e0e0e0 !important;
}
input[type="range"]::-ms-fill-lower,
input[type="range"]::-ms-fill-upper {
  background: #e0e0e0 !important;
}
input[type="range"],
.slider-thumb {
  -webkit-appearance: none !important;
  -moz-appearance: none !important;
  appearance: none !important;
  background: transparent !important;
}
input[type="range"]::-webkit-slider-thumb {
  background: #d94a4a !important;
  border: 4px solid #d94a4a !important;
  outline: 2px solid #d94a4a !important;
}
input[type="range"]::-webkit-slider-thumb:after {
  background: #d94a4a !important;
}
input[type="range"]::-moz-range-thumb {
  background: #d94a4a !important;
  border: 4px solid #d94a4a !important;
  outline: 2px solid #d94a4a !important;
}
input[type="range"]::-moz-range-thumb:after {
  background: #d94a4a !important;
}
input[type="range"]::-ms-thumb {
  background: #d94a4a !important;
  border: 4px solid #d94a4a !important;
  outline: 2px solid #d94a4a !important;
}
input[type="range"]::-ms-thumb:after {
  background: #d94a4a !important;
}
input[type="range"],
.slider-thumb {
  -webkit-appearance: none;
  -moz-appearance: none;
  appearance: none;
  background: transparent;
}
<template>
  <div class="wine-list-page">
    <div class="container">
      <aside class="sidebar">
        <section class="filter-group">
          <h3>종류</h3>
          <div class="checkbox-group rating-group">
            <label><input type="checkbox" value="레드" v-model="selectedTypes" /> 레드</label>
            <label><input type="checkbox" value="화이트" v-model="selectedTypes" /> 화이트</label>
            <label><input type="checkbox" value="로제" v-model="selectedTypes" /> 로제</label>
            <label><input type="checkbox" value="스파클링" v-model="selectedTypes" /> 스파클링</label>
            <label><input type="checkbox" value="디저트" v-model="selectedTypes" /> 디저트</label>
            <label><input type="checkbox" value="주정강화" v-model="selectedTypes" /> 주정강화</label>
          </div>
        </section>
        <section class="filter-group">
          <h3 style="margin-bottom:0.5rem;">가격 <span style="font-size:0.95rem; color:#888;">(KRW)</span></h3>
          <MultiRangeSlider v-model="priceRange" :min="0" :max="1000000" :step="10000" />

        </section>
        <section class="filter-group">
          <h3>맛</h3>
          <div class="taste-group">
            <div>
              <span>당도</span>
              <span class="dots">
                <button v-for="n in 5" :key="n" class="dot-btn" :class="{active: taste.sweet[n-1]}" @click="toggleTaste('sweet', n-1)"></button>
              </span>
            </div>
            <div>
              <span>산도</span>
              <span class="dots">
                <button v-for="n in 5" :key="n" class="dot-btn" :class="{active: taste.acid[n-1]}" @click="toggleTaste('acid', n-1)"></button>
              </span>
            </div>
            <div>
              <span>바디</span>
              <span class="dots">
                <button v-for="n in 5" :key="n" class="dot-btn" :class="{active: taste.body[n-1]}" @click="toggleTaste('body', n-1)"></button>
              </span>
            </div>
            <div>
              <span>타닌</span>
              <span class="dots">
                <button v-for="n in 5" :key="n" class="dot-btn" :class="{active: taste.tannin[n-1]}" @click="toggleTaste('tannin', n-1)"></button>
              </span>
            </div>
          </div>
        </section>
        <section class="filter-group">
          <h3>평점</h3>
          <div class="checkbox-group">
            <label><input type="radio" name="rating-filter" value="4.5" v-model="ratingFilter" />
              <span style="color:#d94a4a">★</span><span style="color:#d94a4a">★</span><span style="color:#d94a4a">★</span><span style="color:#d94a4a">★</span><span style="color:#d94a4a">★</span> 4.5+
            </label>
            <label><input type="radio" name="rating-filter" value="4" v-model="ratingFilter" />
              <span style="color:#d94a4a">★</span><span style="color:#d94a4a">★</span><span style="color:#d94a4a">★</span><span style="color:#d94a4a">★</span><span style="color:#e2b97f">★</span> 4+
            </label>
            <label><input type="radio" name="rating-filter" value="3" v-model="ratingFilter" />
              <span style="color:#d94a4a">★</span><span style="color:#d94a4a">★</span><span style="color:#d94a4a">★</span><span style="color:#e2b97f">★</span><span style="color:#e2b97f">★</span> 3+
            </label>
          </div>
        </section>
        <section class="filter-group">
          <h3>나라</h3>
          <div class="checkbox-group">
            <label><input type="checkbox" /> 프랑스(France)</label>
            <label><input type="checkbox" /> 미국(USA)</label>
            <label><input type="checkbox" /> 이탈리아(Italy)</label>
            <label><input type="checkbox" /> 칠레(Chile)</label>
          </div>
        </section>
      </aside>
      <main class="main-content">
        <div class="top-bar">
          <select v-model="sortType">
            <option value="rating">평점순</option>
            <option value="priceDesc">가격높은순</option>
            <option value="priceAsc">가격낮은순</option>
          </select>
        </div>
        <div class="wine-list">
          <component
            v-for="wine in pagedWines"
            :is="WineCard"
            :key="wine.id"
            :wine="wine"
          />
        </div>
        <div class="pagination">
          <button :disabled="page === 1" @click="goToPage(page - 1)">&lt; Previous</button>
          <button
            v-for="p in pageButtons"
            :key="p"
            :class="{ active: p === page }"
            @click="typeof p === 'number' && goToPage(p)"
            :disabled="p === '...'"
          >
            {{ p }}
          </button>
          <button :disabled="page === totalPages" @click="goToPage(page + 1)">Next &gt;</button>
        </div>
      </main>
    </div>
  </div>
</template>



<script setup>
import { ref, computed, watch } from 'vue'
const discountOnly = ref(false)
import WineCard from '../components/WineCard.vue'
import MultiRangeSlider from '../components/MultiRangeSlider.vue'

const priceRange = ref([0, 1000000])
const maxPriceLabel = computed(() => priceRange.value[1] >= 1000000 ? '₩1,000,000+' : `₩${priceRange.value[1].toLocaleString()}`)

// 종류 체크박스 상태
const selectedTypes = ref([])

// 맛 상태 (각 영역 5개)
const taste = ref({
  sweet: [false, false, false, false, false],
  acid: [false, false, false, false, false],
  body: [false, false, false, false, false],
  tannin: [false, false, false, false, false],
})

// 가격 슬라이더 동작 보정 (좌우 교차 방지)
watch(priceRange, ([min, max]) => {
  if (min > max) priceRange.value = [max, max]
  if (max < min) priceRange.value = [min, min]
})

// 맛 선택 토글 (dot 클릭)
function toggleTaste(type, idx) {
  const arr = taste.value[type]
  // 연속 클릭 시 초기화, 단일/누적 클릭 시 해당 인덱스까지 활성화
  if (arr[idx] && arr.slice(0, idx + 1).every(v => v) && arr.slice(idx + 1).every(v => !v)) {
    for (let i = 0; i < 5; i++) arr[i] = false
  } else {
    for (let i = 0; i < 5; i++) arr[i] = i <= idx
  }
}

// 68개 더미 와인 생성 (가격 0~1,000,000원 고르게 분포)
const wines = ref(Array.from({ length: 68 }, (_, i) => {
  const minPrice = 0;
  const maxPrice = 1000000;
  const price = Math.round(minPrice + (maxPrice - minPrice) * (i / 67) / 10000) * 10000; // 1만원 단위
  return {
    id: i + 1,
    type: i % 2 === 0 ? '화이트' : '레드',
    name: i % 2 === 0 ? `Chardonnay ${i + 1}` : `Cabernet Sauvignon ${i + 1}`,
    price,
    country: i % 2 === 0 ? '프랑스(France)' : '칠레(Chile)',
    rating: (4.3 + (i % 5) * 0.1).toFixed(1),
    image: '/src/assets/MyPage/wine1.png',
    flag: i % 2 === 0 ? '🇫🇷' : '🇨🇱',
  }
}))

// 평점 필터 상태
const ratingFilter = ref("")

// 종류+가격+평점 필터링
const filteredWines = computed(() => {
  return wines.value.filter(wine => {
    const typeOk = selectedTypes.value.length === 0 || selectedTypes.value.includes(wine.type)
    const priceOk = wine.price >= priceRange.value[0] && wine.price <= priceRange.value[1]
    const ratingOk = !ratingFilter.value || parseFloat(wine.rating) >= parseFloat(ratingFilter.value)
    return typeOk && priceOk && ratingOk
  })
})

// 정렬 및 페이지네이션
const sortType = ref('rating')
const page = ref(1)
const pageSize = 10
const totalPages = computed(() => Math.ceil(sortedWines.value.length / pageSize))

const sortedWines = computed(() => {
  let arr = [...filteredWines.value]
  if (sortType.value === 'priceDesc') {
    arr.sort((a, b) => b.price - a.price)
  } else if (sortType.value === 'priceAsc') {
    arr.sort((a, b) => a.price - b.price)
  } else if (sortType.value === 'rating') {
    arr.sort((a, b) => parseFloat(b.rating) - parseFloat(a.rating))
  }
  return arr
})

const pagedWines = computed(() => {
  const start = (page.value - 1) * pageSize
  return sortedWines.value.slice(start, start + pageSize)
})

function goToPage(p) {
  if (p >= 1 && p <= totalPages.value) page.value = p
}

const pageButtons = computed(() => {
  // 페이지 버튼 계산 (1, 2, 3 ... totalPages 구조)
  if (totalPages.value <= 5) return Array.from({ length: totalPages.value }, (_, i) => i + 1)
  if (page.value < 4) return [1, 2, 3, '...', totalPages.value]
  if (page.value > totalPages.value - 3) return [1, '...', totalPages.value - 2, totalPages.value - 1, totalPages.value]
  return [1, '...', page.value, '...', totalPages.value]
})
</script setup>





<style scoped>
.wine-list-page {
  background: #f8f5ef;
  min-height: 100vh;
}
.container {
  display: flex;
  max-width: 1200px;
  margin: 0 auto;
  padding: 32px 0;
}
.sidebar {
  width: 300px;
  background: #f3ede3;
  border-radius: 16px;
  padding: 25px 24px;
  margin-right: 120px;
  box-sizing: border-box;
}
.filter-group {
  margin-bottom: 32px;
}
.filter-group h3 {
  font-size: 1.1rem;
  margin-bottom: 12px;
  color: #7c5e3b;
}
.checkbox-group label {
  display: block;
  margin-bottom: 8px;
  font-size: 0.98rem;
}

/* 평점 라디오 버튼(선택원)만 크기 크게 */
.filter-group h3:contains('평점') + .checkbox-group input[type="radio"] {
  width: 60px;
  height: 60px;
}
/* 혹은 평점 라벨에 별도의 클래스 부여 시 아래처럼 더 명확하게 적용 가능 */

.slider-group {
  margin-bottom: 8px;
}
.price-labels {
  display: flex;
  justify-content: space-between;
  font-size: 0.95rem;
  color: #b6a48a;
  margin-top: 30px;
}
.taste-group > div {
  display: flex;
  align-items: center;
  margin-bottom: 6px;
  font-size: 1.08rem;
}
.taste-group .dots {
  margin-left: 12px;
  display: flex;
  gap: 4px;
}
.dot-btn {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  border: 1.5px solid #c6c6c6;
  background: #fff7e7;
  cursor: pointer;
  transition: background 0.15s, border 0.15s;
  margin: 0 1px;
  padding: 0;
  outline: none;
}
.dot-btn.active {
  background: rgb(236, 186, 186);
}
.dot-btn {
  position: relative;
}
.dot-btn.active:nth-child(1) { background: #f8e6e6; }
.dot-btn.active:nth-child(2) { background: #f1c6c6; }
.dot-btn.active:nth-child(3) { background: #fdb5b5; }
.dot-btn.active:nth-child(4) { background: #f29090; }
.dot-btn.active:nth-child(5) { background: #da5b5b; }
.main-content {
  flex: 1;
}
.top-bar {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  margin-bottom: 18px;
  gap: 8px;
}
.top-bar select {
  width: 130px;
  height: 30px;
  padding-top: 4px;
  padding-bottom: 6px;
  padding-left: 6px;
  font-size: 1.1rem;
}
.top-bar select {
  width: 130px;
}
 .wine-list {
  display: flex;
  flex-direction: column;
  gap: 36px;
}
.wine-card {
  display: flex;
  align-items: center;
  background: #fdf8f1;
  border: 2.5px solid #cdbb9b;
  border-radius: 20px;
  padding: 48px 40px;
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
  font-size: 1.6rem;
  font-weight: bold;
  margin: 0 0 8px 0;
  font-family: 'Cafe24Classictype', serif;
}
.wine-price {
  font-size: 1.15rem;
  margin: 8px 0 4px 0;
  color: #222;
  font-weight: 500;
}
.wine-country {
  font-size: 1.08rem;
  color: #222;
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  gap: 6px;
}
.wine-country .flag {
  font-size: 1.2rem;
}
.wine-rating {
  font-size: 1.35rem;
  color: #b94a4a;
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 8px;
}
.wine-rating .rating-num {
  font-size: 2rem;
  font-weight: bold;
  color: #b94a4a;
}
.stars {
  font-size: 1.3rem;
  letter-spacing: 1px;
}
.like-btn {
  position: absolute;
  top: 22px;
  right: 32px;
  background: none;
  border: 2px solid #cdbb9b;
  border-radius: 50%;
  font-size: 1.7rem;
  color: #b6a48a;
  cursor: pointer;
  width: 38px;
  height: 38px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.2s;
}
.like-btn.liked {
  color: #d94a4a;
  background: #fbe6e6;
  border-color: #d94a4a;
}
.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 6px;
  margin-top: 32px;
}
.pagination button {
  background: none;
  border: none;
  font-size: 1rem;
  color: #7c5e3b;
  padding: 4px 10px;
  border-radius: 6px;
  cursor: pointer;
}
.pagination .active {
  background: #e2b97f;
  color: #fff;
}
/* Price slider custom UI */
.slider-labels {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.2rem;
}
.slider-value {
  font-size: 1.1rem;
  font-weight: 600;
  color: #222;
}
.slider-value s {
  color: #222;
  font-size: 1.1rem;
  font-weight: 600;
}
.slider-block {
  width: 100%;
  margin-bottom: 0.7rem;
}
.custom-slider {
  position: relative;
  width: 100%;
  height: 36px;
  display: flex;
  align-items: center;
}
.slider-thumb {
  position: absolute;
  width: 100%;
  pointer-events: none;
  background: transparent;
  height: 36px;
  margin: 0;
  z-index: 4;
/* 여기서 중괄호가 한 번만 닫혀야 함! */

/* ---- 슬라이더 썸(동그라미) 완전 빨간색, 모든 브라우저 대응 ---- */
.slider-thumb::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  pointer-events: all;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: #d94a4a;
  border: 4px solid #d94a4a;
  box-shadow: 0 2px 6px rgba(0,0,0,0.15);
  cursor: pointer;
  z-index: 10;
  position: relative;
  outline: 2px solid #d94a4a;
}
.slider-thumb::-webkit-slider-thumb:after {
  content: '';
  display: block;
  width: 10px;
  height: 10px;
  background: #d94a4a;
  border-radius: 50%;
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
}
.slider-thumb::-moz-range-thumb {
  -moz-appearance: none;
  appearance: none;
  pointer-events: all;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: #d94a4a;
  border: 4px solid #d94a4a;
  box-shadow: 0 2px 6px rgba(0,0,0,0.15);
  cursor: pointer;
  z-index: 10;
  position: relative;
  outline: 2px solid #d94a4a;
}
.slider-thumb::-moz-range-thumb:after {
  content: '';
  display: block;
  width: 10px;
  height: 10px;
  background: #d94a4a;
  border-radius: 50%;
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
}
.slider-thumb::-ms-thumb {
  appearance: none;
  pointer-events: all;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: #d94a4a;
  border: 4px solid #d94a4a;
  box-shadow: 0 2px 6px rgba(0,0,0,0.15);
  cursor: pointer;
  z-index: 10;
  position: relative;
  outline: 2px solid #d94a4a;
}
.slider-thumb::-ms-thumb:after {
  content: '';
  display: block;
  width: 10px;
  height: 10px;
  background: #d94a4a;
  border-radius: 50%;
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
}
}
.slider-thumb::-webkit-slider-thumb {
  pointer-events: all;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: #d94a4a;
  border: 4px solid #fff;
  box-shadow: 0 2px 6px rgba(0,0,0,0.15);
  cursor: pointer;
  z-index: 10;
  position: relative;
  outline: 2px solid #d94a4a;
}
.slider-thumb::-webkit-slider-thumb:after {
  content: '';
  display: block;
  width: 10px;
  height: 10px;
  background: #d94a4a;
/* Firefox */
.slider-thumb::-moz-range-thumb:after {
  content: '';
  display: block;
  width: 10px;
  height: 10px;
  background: #d94a4a;
  border-radius: 50%;
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
}
/* IE/Edge */
.slider-thumb::-ms-thumb:after {
  content: '';
  display: block;
  width: 10px;
  height: 10px;
  background: #d94a4a;
  border-radius: 50%;
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
}
  border-radius: 50%;
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
}
.slider-thumb::-moz-range-thumb {
  pointer-events: all;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: #d94a4a;
  border: 4px solid #fff;
  box-shadow: 0 2px 6px rgba(0,0,0,0.15);
  cursor: pointer;
  z-index: 10;
  position: relative;
  outline: 2px solid #d94a4a;
}
.slider-thumb::-ms-thumb {
  pointer-events: all;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: #d94a4a;
  border: 4px solid #fff;
  box-shadow: 0 2px 6px rgba(0,0,0,0.15);
  cursor: pointer;
  z-index: 10;
  position: relative;
  outline: 2px solid #d94a4a;
}
.slider-thumb:focus {
  outline: none;
}
.slider-thumb::-webkit-slider-runnable-track {
  height: 10px;
  background: #e0e0e0;
  border-radius: 5px;
}
.slider-thumb::-moz-range-track {
  height: 10px;
  background: #e0e0e0;
  border-radius: 5px;
}
.slider-thumb::-ms-fill-lower,
.slider-thumb::-ms-fill-upper {
  height: 10px;
  background: #e0e0e0;
  border-radius: 5px;
}
.slider-thumb {
  background: transparent;
}
.slider-active-bar {
  position: absolute;
  height: 10px;
  background: #3a3a3a;
  border-radius: 5px;
  z-index: 3;
  top: 50%;
  transform: translateY(-50%);
}
.slider-checkbox-row {
  display: flex;
  align-items: center;
  margin-top: 0.7rem;
  margin-bottom: 0.5rem;
}
.slider-checkbox-row input[type="checkbox"] {
  width: 20px;
  height: 20px;
  margin-right: 0.6rem;
}
.slider-checkbox-row label {
  font-size: 1.05rem;
  color: #222;
  cursor: pointer;
}
</style>
