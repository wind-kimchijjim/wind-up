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
          <h3>맛</h3>
          <div style="font-size:0.85rem; color:#888; margin-top:-0.7rem; margin-bottom:1.5rem;">선택한 단계 이하의 와인을 모두 보여줍니다</div>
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
            <label><input type="radio" name="rating-filter" value="" v-model="ratingFilter" />
              전체
            </label>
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
        <div class="search-result" v-if="searchQuery">
          <h2>"{{ searchQuery }}" 검색 결과</h2>
          <button class="clear-search" @click="clearSearch">검색 초기화</button>
        </div>
        <div class="top-bar">
          <select v-model="sortType">
            <option value="ratingDesc">평점순</option>
            <option value="priceDesc">가격높은순</option>
            <option value="priceAsc">가격낮은순</option>
          </select>
        </div>
        <div class="wine-list">
          <div v-if="loading" class="loading">로딩 중...</div>
          <div v-else-if="error" class="error">{{ error }}</div>
          <WineCard
            v-else
            v-for="wine in wines"
            :key="wine.id"
            :wine="wine"
            @likeChanged="handleLikeChanged"
          />
        </div>
        <div class="pagination" v-if="totalPages > 1">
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
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useWineFilterStore } from '@/stores/wineFilter'
import WineCard from '../components/WineCardList.vue'
import MultiRangeSlider from '../components/MultiRangeSlider.vue'
import { getWineList, mapTypeToAPI, mapCountryToAPI, mapTasteToAPI, mapTypeFromAPI, mapCountryFromAPI, getOtherCountries } from '@/services/wineService'

const route = useRoute()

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

// 검색어 상태
const searchQuery = ref(route.query.query || "")

// Pinia 스토어로 필터 상태 관리
const filterStore = useWineFilterStore()
const selectedCountries = ref(filterStore.filters?.selectedCountries || [])
const priceRange = ref(filterStore.filters?.priceRange || [0, 1000000])
const selectedTypes = ref(filterStore.filters?.selectedTypes || [])
const ratingFilter = ref(filterStore.filters?.ratingFilter || "")
const taste = ref(filterStore.filters?.taste || {
  sweet: [false, false, false, false, false],
  acid: [false, false, false, false, false],
  body: [false, false, false, false, false],
  tannin: [false, false, false, false, false],
})

// API 데이터 상태
const wines = ref([])
const loading = ref(false)
const error = ref(null)

// 페이지네이션 상태  
const page = ref(1)
const pageSize = 10
const totalPages = ref(0)
const totalElements = ref(0)
const sortType = ref('ratingDesc')

const maxPriceLabel = computed(() => priceRange.value[1] >= 1000000 ? '₩1,000,000+' : `₩${priceRange.value[1].toLocaleString()}`)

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

// API 필터 객체 생성
const buildFilters = () => {
  const filters = {}

  // 검색어 필터
  if (searchQuery.value && searchQuery.value.trim() !== '') {
    filters.query = searchQuery.value.trim()
  }

  // 종류 필터
  if (selectedTypes.value.length > 0) {
    filters.type = selectedTypes.value.map(mapTypeToAPI)
  }

  // 가격 필터
  if (priceRange.value[0] > 0 || priceRange.value[1] < 1000000) {
    filters.price = {
      min: priceRange.value[0],
      max: priceRange.value[1] >= 1000000 ? null : priceRange.value[1]
    }
  }

  // 평점 필터
  if (ratingFilter.value && ratingFilter.value !== '') {
    filters.expertRating = parseFloat(ratingFilter.value)
    console.log('평점 필터 적용:', filters.expertRating)
  }

  // 맛 필터
  const tasteFilters = {}
  const sweetValue = mapTasteToAPI(taste.value.sweet)
  const acidValue = mapTasteToAPI(taste.value.acid)  
  const tannicValue = mapTasteToAPI(taste.value.tannin)
  const boldValue = mapTasteToAPI(taste.value.body)

  if (sweetValue) tasteFilters.sweet = sweetValue
  if (acidValue) tasteFilters.acidic = acidValue
  if (tannicValue) tasteFilters.tannic = tannicValue  
  if (boldValue) tasteFilters.bold = boldValue

  if (Object.keys(tasteFilters).length > 0) {
    filters.taste = tasteFilters
  }

  // 국가 필터
  if (selectedCountries.value.length > 0) {
    const mappedCountries = []
    selectedCountries.value.forEach(country => {
      if (country === '미국') {
        // 미국의 경우 가능한 모든 형태를 추가
        mappedCountries.push('United States', 'USA', 'US')
      } else if (country === '기타나라') {
        // 기타 나라의 경우 주요 10개국을 제외한 모든 국가 추가
        const otherCountries = getOtherCountries()
        console.log('기타나라로 전송할 국가들:', otherCountries)
        mappedCountries.push(...otherCountries)
      } else {
        mappedCountries.push(mapCountryToAPI(country))
      }
    })
    console.log('선택된 국가(한국어):', selectedCountries.value)
    console.log('API로 전송할 국가(영어):', mappedCountries)
    filters.countries = mappedCountries
  }

  console.log('최종 필터 객체:', filters) // 전체 필터 디버깅
  return filters
}

// 와인 데이터 로드
const loadWines = async () => {
  loading.value = true
  error.value = null

  try {
    const filters = buildFilters()
    const response = await getWineList(filters, page.value, pageSize, sortType.value)
    
    if (response.isSuccess) {
      // API 응답을 프론트엔드 형식으로 변환
      wines.value = response.result.content.map(wine => {
        const koreanCountry = mapCountryFromAPI(wine.country)
        // 평점 디버깅
        if (ratingFilter.value) {
          console.log(`와인 ${wine.name}: 평점 ${wine.expertRating}, 필터 ${ratingFilter.value}`)
        }
        return {
          id: wine.id,
          name: wine.name,
          type: mapTypeFromAPI(wine.type),
          price: wine.price,
          country: koreanCountry,
          originalCountry: wine.country, // 이미지용으로 원본 영어 국가명 보관
          rating: wine.expertRating?.toFixed(1) || '0.0',
          abv: wine.abv,
          image: wine.imgUrl || getWineImage(mapTypeFromAPI(wine.type)), // API 이미지 우선, 없으면 기본 이미지
          flag: getCountryFlag(wine.country),
          liked: wine.liked || false,
          vintage: wine.vintage,
          imgUrl: wine.imgUrl
        }
      })
      
      totalPages.value = response.result.page.totalPages
      totalElements.value = response.result.page.totalElements
    } else {
      error.value = response.message || '와인 목록을 불러오는데 실패했습니다.'
    }
  } catch (err) {
    console.error('와인 목록 로드 에러:', err)
    error.value = '서버 연결에 실패했습니다.'
  } finally {
    loading.value = false
  }
}

// 좋아요 상태 변경 처리
function handleLikeChanged({ wineId, liked }) {
  // 현재 와인 목록에서 해당 와인의 좋아요 상태 업데이트
  const wineIndex = wines.value.findIndex(wine => wine.id === wineId)
  if (wineIndex !== -1) {
    wines.value[wineIndex].liked = liked
  }
}

// 국가별 깃발 이모지 매핑
const getCountryFlag = (country) => {
  const flagMap = {
    'France': '🇫🇷',
    'Italy': '🇮🇹', 
    'USA': '🇺🇸',
    'Spain': '🇪🇸',
    'Germany': '🇩🇪',
    'Portugal': '🇵🇹',
    'Australia': '🇦🇺',
    'Chile': '🇨🇱',
    'Argentina': '🇦🇷',
    'South Africa': '🇿🇦',
    'New Zealand': '🇳🇿',
    'Austria': '🇦🇹',
    'Greece': '🇬🇷',
    'Hungary': '🇭🇺',
    'Lebanon': '🇱🇧',
    'Croatia': '🇭🇷'
  }
  return flagMap[country] || '🍷'
}

// 페이지 이동
function goToPage(p) {
  if (p >= 1 && p <= totalPages.value) {
    page.value = p
    loadWines()
  }
}

// 페이지 버튼 계산
const pageButtons = computed(() => {
  if (totalPages.value <= 5) return Array.from({ length: totalPages.value }, (_, i) => i + 1)
  if (page.value < 4) return [1, 2, 3, '...', totalPages.value]
  if (page.value > totalPages.value - 3) return [1, '...', totalPages.value - 2, totalPages.value - 1, totalPages.value]
  return [1, '...', page.value, '...', totalPages.value]
})

// 정렬 변경 시 와인 재로드
watch(sortType, () => {
  page.value = 1
  loadWines()
})

// 필터 변경 시 와인 재로드 및 Pinia에 저장 (디바운스 적용)
let filterTimeout
const reloadWithFilters = () => {
  clearTimeout(filterTimeout)
  filterTimeout = setTimeout(() => {
    page.value = 1
    // 필터 상태를 Pinia에 저장
    filterStore.setFilters({
      selectedCountries: selectedCountries.value,
      priceRange: priceRange.value,
      selectedTypes: selectedTypes.value,
      ratingFilter: ratingFilter.value,
      taste: taste.value
    })
    loadWines()
  }, 500)
}

watch([selectedTypes, priceRange, ratingFilter, taste, selectedCountries, searchQuery], reloadWithFilters, { deep: true })

// 검색 초기화 함수
const clearSearch = () => {
  searchQuery.value = ""
}
// URL 쿼리 파라미터 변경 감지
watch(() => route.query.query, (newQuery) => {
  searchQuery.value = newQuery || ""
})

// 컴포넌트 마운트 시 초기 데이터 로드
onMounted(() => {
  // Pinia에 저장된 필터가 있으면 복원
  if (filterStore.filters) {
    selectedCountries.value = filterStore.filters.selectedCountries || []
    priceRange.value = filterStore.filters.priceRange || [0, 1000000]
    selectedTypes.value = filterStore.filters.selectedTypes || []
    ratingFilter.value = filterStore.filters.ratingFilter || ""
    taste.value = filterStore.filters.taste || {
      sweet: [false, false, false, false, false],
      acid: [false, false, false, false, false],
      body: [false, false, false, false, false],
      tannin: [false, false, false, false, false],
    }
  }
  loadWines()
})
</script>