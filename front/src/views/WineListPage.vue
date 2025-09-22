<style scoped src="../styles/WineListPage.css"></style>

<template>
  <div class="wine-list-page">
    <div class="container">
      <aside class="sidebar">
        <section class="filter-group">
          <h3>종류</h3>
          <div class="checkbox-group rating-group">
            <label class="custom-checkbox">
              <input type="checkbox" value="레드" v-model="selectedTypes" />
              <span class="cbx" :class="{ checked: selectedTypes.includes('레드') }"></span>
              레드
            </label>
            <label class="custom-checkbox">
              <input type="checkbox" value="화이트" v-model="selectedTypes" />
              <span class="cbx" :class="{ checked: selectedTypes.includes('화이트') }"></span>
              화이트
            </label>
            <label class="custom-checkbox">
              <input type="checkbox" value="로제" v-model="selectedTypes" />
              <span class="cbx" :class="{ checked: selectedTypes.includes('로제') }"></span>
              로제
            </label>
            <label class="custom-checkbox">
              <input type="checkbox" value="스파클링" v-model="selectedTypes" />
              <span class="cbx" :class="{ checked: selectedTypes.includes('스파클링') }"></span>
              스파클링
            </label>
            <label class="custom-checkbox">
              <input type="checkbox" value="디저트" v-model="selectedTypes" />
              <span class="cbx" :class="{ checked: selectedTypes.includes('디저트') }"></span>
              디저트
            </label>
            <label class="custom-checkbox">
              <input type="checkbox" value="주정강화" v-model="selectedTypes" />
              <span class="cbx" :class="{ checked: selectedTypes.includes('주정강화') }"></span>
              주정강화
            </label>

          </div>
        </section>
        <section class="filter-group">
          <h3 style="margin-bottom:1.3rem;">가격 <span style="font-size:0.95rem; color:#888;">(KRW)</span></h3>
          <MultiRangeSlider v-model="priceRange" :min="0" :max="1000000" :step="10000" />

        </section>
        <section class="filter-group">
          <h3>도수</h3>
          <div class="checkbox-group">
            <label><input type="radio" name="abv-filter" value="lt10" v-model="abvFilter" /> 10도 미만</label>
            <label><input type="radio" name="abv-filter" value="10to20" v-model="abvFilter" /> 10 ~ 20도</label>
            <label><input type="radio" name="abv-filter" value="gte20" v-model="abvFilter" /> 20도 이상</label>
          </div>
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
            <label class="custom-checkbox">
              <input type="checkbox" value="프랑스" v-model="selectedCountries" />
              <span class="cbx" :class="{ checked: selectedCountries.includes('프랑스') }"></span>
              프랑스
            </label>
            <label class="custom-checkbox">
              <input type="checkbox" value="이탈리아" v-model="selectedCountries" />
              <span class="cbx" :class="{ checked: selectedCountries.includes('이탈리아') }"></span>
              이탈리아
            </label>
            <label class="custom-checkbox">
              <input type="checkbox" value="칠레" v-model="selectedCountries" />
              <span class="cbx" :class="{ checked: selectedCountries.includes('칠레') }"></span>
              칠레
            </label>
            <label class="custom-checkbox">
              <input type="checkbox" value="아르헨티나" v-model="selectedCountries" />
              <span class="cbx" :class="{ checked: selectedCountries.includes('아르헨티나') }"></span>
              아르헨티나
            </label>
            <label class="custom-checkbox">
              <input type="checkbox" value="미국" v-model="selectedCountries" />
              <span class="cbx" :class="{ checked: selectedCountries.includes('미국') }"></span>
              미국
            </label>
            <label class="custom-checkbox">
              <input type="checkbox" value="호주" v-model="selectedCountries" />
              <span class="cbx" :class="{ checked: selectedCountries.includes('호주') }"></span>
              호주
            </label>
            <label class="custom-checkbox">
              <input type="checkbox" value="뉴질랜드" v-model="selectedCountries" />
              <span class="cbx" :class="{ checked: selectedCountries.includes('뉴질랜드') }"></span>
              뉴질랜드
            </label>
            <label class="custom-checkbox">
              <input type="checkbox" value="스페인" v-model="selectedCountries" />
              <span class="cbx" :class="{ checked: selectedCountries.includes('스페인') }"></span>
              스페인
            </label>
            <label class="custom-checkbox">
              <input type="checkbox" value="독일" v-model="selectedCountries" />
              <span class="cbx" :class="{ checked: selectedCountries.includes('독일') }"></span>
              독일
            </label>
            <label class="custom-checkbox">
              <input type="checkbox" value="포르투갈" v-model="selectedCountries" />
              <span class="cbx" :class="{ checked: selectedCountries.includes('포르투갈') }"></span>
              포르투갈
            </label>
            <label class="custom-checkbox">
              <input type="checkbox" value="기타나라" v-model="selectedCountries" />
              <span class="cbx" :class="{ checked: selectedCountries.includes('기타나라') }"></span>
              기타 나라
            </label>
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
// 나라 체크박스 상태

import { ref, computed, watch } from 'vue'
import WineCard from '../components/WineCardList.vue'
import MultiRangeSlider from '../components/MultiRangeSlider.vue'

import redWineImg from '@/assets/와인 목록 페이지/레드와인.png'
import whiteWineImg from '@/assets/와인 목록 페이지/화이트와인.png'
import roseWineImg from '@/assets/와인 목록 페이지/로제와인.png'
import sparklingWineImg from '@/assets/와인 목록 페이지/스파클링와인.png'
import dessertWineImg from '@/assets/와인 목록 페이지/디저트와인.png'
import fortifiedWineImg from '@/assets/와인 목록 페이지/주정강화와인.png'

function getWineImage(type) {
  switch (type) {
    case '레드': return redWineImg
    case '화이트': return whiteWineImg
    case '로제': return roseWineImg
    case '스파클링': return sparklingWineImg
    case '디저트': return dessertWineImg
    case '주정강화': return fortifiedWineImg
    default: return redWineImg
  }
}

const selectedCountries = ref([])
const abvFilter = ref("")
const discountOnly = ref(false)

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

// 68개 더미 와인 생성 (가격 0~1,000,000원 고르게 분포, 도수 랜덤)
const wineTypes = [
  { type: '레드', name: 'Red Wine', country: '프랑스(France)', flag: '🇫🇷' },
  { type: '화이트', name: 'White Wine', country: '이탈리아(Italy)', flag: '🇮🇹' },
  { type: '로제', name: 'Rosé Wine', country: '미국(USA)', flag: '🇺🇸' },
  { type: '스파클링', name: 'Sparkling Wine', country: '스페인(Spain)', flag: '🇪🇸' },
  { type: '디저트', name: 'Dessert Wine', country: '독일(Germany)', flag: '🇩🇪' },
  { type: '주정강화', name: 'Fortified Wine', country: '포르투갈(Portugal)', flag: '🇵🇹' },
];
const wines = ref([
  ...wineTypes.map((w, idx) => ({
    id: idx + 1,
    type: w.type,
    name: w.name,
    price: 30000 + idx * 10000,
    country: w.country,
    rating: (4.0 + idx * 0.1).toFixed(1),
    abv: 10 + idx * 2,
    image: getWineImage(w.type),
    flag: w.flag,
  })),
  ...Array.from({ length: 62 }, (_, i) => {
    const minPrice = 0;
    const maxPrice = 1000000;
    const price = Math.round(minPrice + (maxPrice - minPrice) * (i / 61) / 10000) * 10000;
    const abv = Math.round((Math.random() * 30) * 10) / 10;
    // 나머지는 랜덤하게 6종류 중 하나로 분포
    const t = wineTypes[i % 6];
    return {
      id: i + 7,
      type: t.type,
      name: `${t.name} ${i + 7}`,
      price,
      country: t.country,
      rating: (4.3 + (i % 5) * 0.1).toFixed(1),
      abv,
      image: getWineImage(t.type),
      flag: t.flag,
    };
  })
])

// 평점 필터 상태
const ratingFilter = ref("")

// 종류+가격+평점+도수+나라 필터링
const filteredWines = computed(() => {
  return wines.value.filter(wine => {
    const typeOk = selectedTypes.value.length === 0 || selectedTypes.value.includes(wine.type)
    const priceOk = wine.price >= priceRange.value[0] && wine.price <= priceRange.value[1]
    const ratingOk = !ratingFilter.value || parseFloat(wine.rating) >= parseFloat(ratingFilter.value)
    // 도수 필터: wine.abv(도수)가 있다고 가정, 없으면 임의로 12.5로 처리
    let abv = wine.abv !== undefined ? wine.abv : 12.5;
    let abvOk = true;
    if (abvFilter.value === 'lt10') abvOk = abv < 10;
    else if (abvFilter.value === '10to20') abvOk = abv >= 10 && abv < 20;
    else if (abvFilter.value === 'gte20') abvOk = abv >= 20;
    // 나라 필터
  // wine.country가 "프랑스(France)" 등으로 되어 있으니, 앞부분만 비교
  const countryName = wine.country.split('(')[0];
  const countryOk = selectedCountries.value.length === 0 || selectedCountries.value.includes(countryName);
    return typeOk && priceOk && ratingOk && abvOk && countryOk;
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
