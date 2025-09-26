<template>
  <div class="wine-page">
    <!-- ===== 상단 2열: 이미지 / 본문+스펙 ===== -->
    <section class="top-grid">
      <!-- 1) 왼쪽: 와인 이미지 -->
      <div class="col image-col">
        <div
          class="image-box"
          ref="imageBoxRef"
          :style="{
            '--imageBoxW': imageBoxW,
            '--imageBoxH': imageBoxH,
            '--bottleMaxH': bottleMaxH,
            '--bottleMaxW': bottleMaxW
          }"
        >
          <button
            class="like-btn detail"
            :class="{ liked }"
            @click.stop="toggleLike"
            :aria-label="liked ? '관심 해제' : '관심 등록'"
          >
            <span v-if="liked" class="heart">❤️</span>
            <span v-else class="heart-outline">♡</span>
          </button>

          <!-- ★ 병 이미지에 bottle 클래스 고정 -->
          <img
            class="bottle"
            :src="wine.imgUrl ? wine.imgUrl.replace('_x300', '_x600') : wineImage"
            alt="wine bottle"
          />
        </div>
      </div>

      <!-- 2) 오른쪽: 본문 + 스펙 -->
      <div class="col content-col">
        <div class="breadcrumbs">
          <!-- ★ 리스트 카드와 스타일 매칭 -->
          <span :class="['pill', typeClassForStyle]">{{ typeKo }}</span>
          <span class="country">
            <img v-if="countryImage" :src="countryImage" alt="" class="country-flag" />
            {{ wine.country }}<template v-if="wine.region"> ({{ wine.region }})</template>
          </span>
        </div>

        <h1 class="title">{{ wine.name }}</h1>

        <!-- 메타 한 줄 -->
        <p class="meta bleed">
          {{ wine.winery || 'Unknown Winery' }}
          <template v-if="wine.region || wine.country">
            · {{ [wine.region, wine.country].filter(Boolean).join(', ') }}
          </template>
          <template v-if="wine.vintage"> · {{ wine.vintage }}</template>
        </p>

        <!-- 상단 별점 -->
        <div class="rating-row" :class="{ 'is-empty': !hasScore }">
          <div class="stars">
            <span
              v-for="i in 5"
              :key="i"
              :class="[
                'star',
                {
                  on: i <= Math.floor(displayScore || 0),
                  half: i === Math.floor(displayScore || 0) + 1 && (displayScore || 0) % 1 >= 0.5
                }
              ]"
            >★</span>
          </div>
          <span class="score">
            {{ hasScore ? displayScore?.toFixed(1) + '/5' : '평가 대기중' }}
          </span>
        </div>

        <div class="price">₩{{ (wine.price || 0).toLocaleString() }}</div>

        <!-- desc 아래부터 2열 -->
        <div class="content-two-col">
          <!-- 설명 -->
          <p class="desc bleed">
            {{ wine.description || '설명이 없습니다.' }}
          </p>

          <!-- 특징 한 줄 -->
          <div class="features-clip bleed">
            <div class="features-row">
              <div v-for="(val, key) in wine.features" :key="key" class="feature">
                <span class="label">{{ key }}</span>
                <div class="dots">
                  <span v-for="i in 5" :key="i" :class="['dot', { active: i <= val }]"></span>
                </div>
              </div>
            </div>
          </div>

          <!-- 왼쪽 컬럼: 아로마/음식 -->
          <div class="left-col">
            <div class="icon-section">
              <h4>아로마</h4>
              <ul class="icon-grid">
                <li v-for="a in aromasUi" :key="a.key" class="ico-card">
                  <img :src="a.iconUrl" :alt="a.ko" class="ico" />
                  <div class="ico-title">{{ a.ko }}</div>
                  <div v-if="a.koHint" class="ico-desc">{{ a.koHint }}</div>
                </li>
              </ul>
            </div>

            <div class="icon-section">
              <h4>음식매칭</h4>
              <ul class="icon-grid">
                <li v-for="p in pairingsUi" :key="p.key" class="ico-card">
                  <img :src="p.iconUrl" :alt="p.ko" class="ico" />
                  <div class="ico-title">{{ p.ko }}</div>
                  <div v-if="p.koHint" class="ico-desc">{{ p.koHint }}</div>
                </li>
              </ul>
            </div>
          </div>

          <!-- 오른쪽 컬럼: 스펙 카드 -->
          <aside class="specs-card" ref="specsRef">
            <ul class="specs">
              <li><span>와이너리</span><b>{{ wine.winery || '-' }}</b></li>
              <li><span>알콜</span><b>{{ wine.abv ? `${wine.abv}%` : '-' }}</b></li>
              <li><span>지역</span><b>{{ wine.region || '-' }}</b></li>
              <li><span>품종</span><b>{{ wine.grapes || '-' }}</b></li>
              <li><span>빈티지</span><b>{{ wine.vintage ?? '-' }}</b></li>
            </ul>
          </aside>
        </div>
      </div>
    </section>

    <!-- ===== 비슷한 와인 ===== -->
    <section class="similar-wrap" ref="similarRef">
      <div class="similar-inner" ref="similarInnerRef">
        <h4 class="similar-title">이 와인과 비슷한 와인</h4>

        <p v-if="loadingSimilar" class="meta">비슷한 와인 불러오는 중…</p>
        <p v-if="similarError" class="error-msg">{{ similarError }}</p>

        <div class="cards detail-cards">
          <WineCard
            v-for="w in wines"
            :key="w.id"
            v-bind="w"
            :clickable="true"
            :show-button="false"
            @click="$router.push({ name:'WineDetail', params:{ id:w.id } })"
          />
        </div>
      </div>
    </section>

    <!-- ===== 리뷰 (샘플) ===== -->
    <section class="reviews-wrap">
      <div class="reviews-header">
        <h3>All Reviews <small>({{ reviews.length }})</small></h3>
        <div class="reviews-actions">
          <select v-model="sortBy" aria-label="sort reviews">
            <option value="latest">최신순</option>
            <option value="rating_desc">평점 높은 순</option>
            <option value="rating_asc">평점 낮은 순</option>
          </select>
          <button class="btn" type="button" @click.stop.prevent="openModal">Write a Review</button>
        </div>
      </div>

      <ul class="review-list">
        <li v-for="r in displayedReviews" :key="r.id" class="review-card">
          <div class="review-top">
            <div class="stars">
              <span v-for="i in 5" :key="i" :class="['star', { on: i <= Math.round(r.rating) }]">★</span>
            </div>
            <span class="name">{{ r.author }}</span>

            <div class="review-actions">
              <button class="icon-btn" type="button" @click="startEdit(r)">수정</button>
              <button class="icon-btn danger" type="button" @click="deleteReview(r.id)">삭제</button>
            </div>
          </div>

          <template v-if="editingId !== r.id">
            <p class="content">{{ r.content }}</p>
            <span class="date">{{ r.date }}</span>
          </template>

          <template v-else>
            <textarea
              v-model.trim="editText"
              class="review-edit-textarea"
              :maxlength="MAX_LEN"
              rows="4"
              placeholder="리뷰를 입력해주세요."
            ></textarea>

            <div class="edit-help">
              <span :class="['counter', { invalid: editText.length < MIN_LEN || editText.length > MAX_LEN }]">
                {{ editText.length }} / {{ MAX_LEN }}
              </span>
              <span class="hint">최소 {{ MIN_LEN }}자 이상, 최대 {{ MAX_LEN }}자</span>
            </div>

            <p v-if="editError" class="error-msg">{{ editError }}</p>

            <div class="edit-actions">
              <button class="btn" type="button" @click="saveEdit(r.id)">저장</button>
              <button class="btn ghost" type="button" @click="cancelEdit">취소</button>
            </div>
          </template>
        </li>
      </ul>

      <div class="reviews-footer">
        <button class="btn ghost" type="button" @click="loadMore()">Load More Reviews</button>
      </div>
    </section>

    <!-- ===== 리뷰 작성 모달 ===== -->
    <teleport to="body">
      <div
        v-if="showModal"
        class="modal-overlay"
        role="dialog"
        aria-modal="true"
        aria-labelledby="reviewModalTitle"
        @click.self="closeModal"
      >
        <form class="modal-card" @submit.prevent="submitReview" @keydown.esc="closeModal" tabindex="0">
          <div class="modal-header">
            <h3 id="reviewModalTitle">Write a Review</h3>
            <button class="modal-close" type="button" aria-label="close" @click="closeModal">✕</button>
          </div>

          <div class="modal-body">
            <label class="rating-label">별점을 선택해주세요</label>
            <div class="rating-input" @mouseleave="hoverRating = 0">
              <div class="stars-wrap">
                <button
                  v-for="i in 5"
                  :key="i"
                  type="button"
                  class="star-btn"
                  :aria-label="starAria(i)"
                  @mousemove="onHoverMove($event, i)"
                  @click="setRatingFromMouse($event, i)"
                  @touchstart.prevent="setRatingFromTouch($event, i)"
                >
                  <span class="star-stack">
                    <span class="star-base">★</span>
                    <span class="star-fill" :style="{ width: fillPercent(i) + '%' }">★</span>
                  </span>
                </button>

                <span class="rating-text">{{ selectedRatingText }}</span>
              </div>
            </div>

            <label class="textarea-label" for="reviewText">리뷰</label>
            <textarea
              id="reviewText"
              class="review-textarea"
              v-model.trim="reviewText"
              :maxlength="MAX_LEN"
              rows="5"
              placeholder="리뷰를 입력해주세요 (최소 20자)."
            ></textarea>

            <div class="field-help">
              <span :class="['counter', { invalid: reviewText.length < MIN_LEN || reviewText.length > MAX_LEN }]">
                {{ reviewText.length }} / {{ MAX_LEN }}
              </span>
              <span class="hint">최소 {{ MIN_LEN }}자 이상, 최대 {{ MAX_LEN }}자</span>
            </div>

            <p v-if="errorMsg" class="error-msg">{{ errorMsg }}</p>
          </div>

          <div class="modal-footer">
            <button class="btn ghost" type="button" @click="closeModal">취소</button>
            <button class="btn" type="submit" :disabled="!canSubmit" :title="!canSubmit ? '별점 + 최소 20자 리뷰가 필요해요' : ''">
              등록
            </button>
          </div>
        </form>
      </div>
    </teleport>
  </div>
</template>

<script setup>
import { ref, computed, watch, reactive, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import axios from 'axios'
import wineImage from '@/assets/chat_bot/sample.png'
import WineCard from '@/components/WineCard.vue'
import { getCountryImagePath } from '@/utils/countryUtils.js'

/* ========= 라우트 & 상태 ========= */
const route = useRoute()
const wineId = computed(() => Number(route.params.id))

const loading = ref(false)
const loadError = ref('')

/* ========= 상세 데이터 ========= */
const wine = reactive({
  id: null,
  name: '',
  imgUrl: '',
  rating: null,
  price: 0,
  description: '',
  features: { 당도: 0, 산도: 0, 바디: 0, 탄닌: 0 },
  aromas: [],
  foodPairing: [],
  abv: null,
  country: '',
  region: '',
  grapes: '',
  vintage: null,
  type: '',
  liked: false,
  winery: '',
})

// 디테일 페이지용 국기 이미지
const countryImage = computed(() => {
  const c = wine.country || ''
  if (!c) return null
  return getCountryImagePath(c)
})

/* ========= 타입/텍스트 ========= */
const toKoType = (t) => {
  const norm = (t || '')
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .trim()
    .toLowerCase()

  const MAP = {
    red: '레드',
    white: '화이트',
    rose: '로제',
    sparkling: '스파클링',
    dessert: '디저트',
    fortified: '주정강화',
  }
  return MAP[norm] ?? (t || '')
}

const typeKo = computed(() => toKoType(wine?.type))
const typeClassForStyle = computed(() => typeKo.value || '')

/* ========= 좋아요 (로컬) ========= */
const liked = ref(false)

// 와인 데이터에서 초기 좋아요 상태 설정
watch(() => wine.liked, (newLiked) => {
  if (newLiked !== undefined) {
    liked.value = newLiked
  }
}, { immediate: true })

async function toggleLike() {
  try {
    const token = localStorage.getItem('accessToken')
    if (!token) {
      alert('로그인이 필요합니다.')
      return
    }

    const { likeWine, unlikeWine } = await import('@/services/wineLikeService.js')
    const newLikedState = !liked.value
    
    if (newLikedState) {
      await likeWine(wine.id)
    } else {
      await unlikeWine(wine.id)
    }
    
    liked.value = newLikedState
    
    // 원본 데이터도 업데이트
    if (wine) {
      wine.liked = newLikedState
    }
    
  } catch (error) {
    console.error('좋아요 처리 실패:', error)
    if (error.message === '로그인이 필요합니다.') {
      alert('로그인이 필요합니다.')
    } else {
      alert('좋아요 처리에 실패했습니다.')
    }
  }
}

/* ========= 아이콘 매핑 ========= */
const DEFAULT_ICON = new URL('@/assets/detail/default.png', import.meta.url).href
const AROMA_ICON_MAP = {
  '숙성 향': new URL('@/assets/detail/aromas/숙성향.png', import.meta.url).href,
  '검은 과일 향': new URL('@/assets/detail/aromas/검은과일향.png', import.meta.url).href,
  '시트러스': new URL('@/assets/detail/aromas/시트러스.png', import.meta.url).href,
  '말린 과일 향': new URL('@/assets/detail/aromas/말린과일향.png', import.meta.url).href,
  '흙 향': new URL('@/assets/detail/aromas/흙향.png', import.meta.url).href,
  '꽃향기': new URL('@/assets/detail/aromas/꽃향기.png', import.meta.url).href,
  '오크 향': new URL('@/assets/detail/aromas/오크향.png', import.meta.url).href,
  '붉은 과일향': new URL('@/assets/detail/aromas/붉은과일향.png', import.meta.url).href,
  '스파이스': new URL('@/assets/detail/aromas/스파이스.png', import.meta.url).href,
  '나무 열매 향': new URL('@/assets/detail/aromas/나무열매향.png', import.meta.url).href,
  '열대 과일 향': new URL('@/assets/detail/aromas/열대과일향.png', import.meta.url).href,
  '채소 향': new URL('@/assets/detail/aromas/채소향.png', import.meta.url).href,
  '발효 향': new URL('@/assets/detail/aromas/발효향.png', import.meta.url).href,
}
const PAIRING_ICON_MAP = {
  '정크푸드': new URL('@/assets/detail/pairings/정크푸드.png', import.meta.url).href,
  '식전주': new URL('@/assets/detail/pairings/식전주.png', import.meta.url).href,
  '전채 및 스낵': new URL('@/assets/detail/pairings/전채및스낵.png', import.meta.url).href,
  '소고기': new URL('@/assets/detail/pairings/소고기.png', import.meta.url).href,
  '블루 치즈': new URL('@/assets/detail/pairings/블루치즈.png', import.meta.url).href,
  '훈제육': new URL('@/assets/detail/pairings/훈제육.png', import.meta.url).href,
  '과일디저트': new URL('@/assets/detail/pairings/과일디저트.png', import.meta.url).href,
  '사슴': new URL('@/assets/detail/pairings/사슴.png', import.meta.url).href,
  '산양유 치즈': new URL('@/assets/detail/pairings/산양유치즈.png', import.meta.url).href,
  '양고기': new URL('@/assets/detail/pairings/양고기.png', import.meta.url).href,
  '저지방 생선': new URL('@/assets/detail/pairings/저지방생선.png', import.meta.url).href,
  '하드 치즈': new URL('@/assets/detail/pairings/하드치즈.png', import.meta.url).href,
  '부드러운 치즈': new URL('@/assets/detail/pairings/부드러운치즈.png', import.meta.url).href,
  '버섯': new URL('@/assets/detail/pairings/버섯.png', import.meta.url).href,
  '파스타': new URL('@/assets/detail/pairings/파스타.png', import.meta.url).href,
  '돼지고기': new URL('@/assets/detail/pairings/돼지고기.png', import.meta.url).href,
  '가금류': new URL('@/assets/detail/pairings/가금류.png', import.meta.url).href,
  '기름진 생선': new URL('@/assets/detail/pairings/기름진생선.png', import.meta.url).href,
  '갑각류': new URL('@/assets/detail/pairings/갑각류.png', import.meta.url).href,
  '매운 음식': new URL('@/assets/detail/pairings/매운음식.png', import.meta.url).href,
  '달콤한 디저트': new URL('@/assets/detail/pairings/달콤한디저트.png', import.meta.url).href,
  '송아지고기': new URL('@/assets/detail/pairings/송아지고기.png', import.meta.url).href,
  '채식 요리': new URL('@/assets/detail/pairings/채식요리.png', import.meta.url).href,
}

const aromasUi = computed(() =>
  (wine.aromas || []).map(k => ({ key: k, ko: k, koHint: '', iconUrl: AROMA_ICON_MAP[k] || DEFAULT_ICON }))
)
const pairingsUi = computed(() =>
  (wine.foodPairing || []).map(k => ({ key: k, ko: k, koHint: '', iconUrl: PAIRING_ICON_MAP[k] || DEFAULT_ICON }))
)

/* ========= 비슷한 와인 카드 ========= */
const wines = ref([])

/* ========= 별점 ========= */
const displayScore = computed(() => {
  const v = Number(wine.rating)
  return Number.isFinite(v) ? Math.min(5, Math.max(0, v)) : null
})
const hasScore = computed(() => displayScore.value != null)

/* ========= 레이아웃 정렬 ========= */
const imageBoxRef = ref(null)
const specsRef = ref(null)
const similarRef = ref(null)
const similarInnerRef = ref(null)

function alignSpecsToImageBottom() {
  const img = imageBoxRef.value
  const specs = specsRef.value
  if (!img || !specs) return
  if (window.innerWidth <= 1024) { specs.style.marginTop = ''; return }
  const imgRect = img.getBoundingClientRect()
  const specsRect = specs.getBoundingClientRect()
  const scrollY = window.scrollY || document.documentElement.scrollTop || 0
  const imgBottom = imgRect.top + scrollY + imgRect.height
  const specsTopNow = specsRect.top + scrollY
  const desiredTop = imgBottom - specsRect.height
  let offset = Math.round(desiredTop - specsTopNow)
  if (offset < 0) offset = 0
  specs.style.marginTop = `${offset}px`
}
function alignSimilarToImageLeft() {
  const img = imageBoxRef.value
  const outer = similarRef.value
  const inner = similarInnerRef.value
  if (!img || !outer || !inner) return
  if (window.innerWidth <= 1024) { inner.style.marginLeft = ''; return }
  const imgLeft   = img.getBoundingClientRect().left + window.scrollX
  const outerLeft = outer.getBoundingClientRect().left + window.scrollX
  const delta = Math.max(0, Math.round(imgLeft - outerLeft))
  inner.style.marginLeft = `${delta}px`
}
let raf1 = 0, raf2 = 0
function scheduleAlign() {
  cancelAnimationFrame(raf1); cancelAnimationFrame(raf2)
  raf1 = requestAnimationFrame(() => {
    raf2 = requestAnimationFrame(() => {
      alignSpecsToImageBottom()
      alignSimilarToImageLeft()
    })
  })
}
let ro
onMounted(() => {
  nextTick(() => {
    scheduleAlign()
    window.addEventListener('resize', scheduleAlign)
    window.addEventListener('load', scheduleAlign)
    ro = new ResizeObserver(scheduleAlign)
    if (imageBoxRef.value) ro.observe(imageBoxRef.value)
    if (specsRef.value) ro.observe(specsRef.value)
    if (similarRef.value) ro.observe(similarRef.value)
    if (similarInnerRef.value) ro.observe(similarInnerRef.value)
  })
  document.fonts?.ready?.then(scheduleAlign)
})
onBeforeUnmount(() => {
  window.removeEventListener('resize', scheduleAlign)
  window.removeEventListener('load', scheduleAlign)
  ro?.disconnect?.()
})

/* ========= 리뷰 (샘플) ========= */
const sortBy = ref('latest')
const reviews = ref([])
const visibleCount = ref(10)
const displayedReviews = computed(() => reviews.value.slice(0, visibleCount.value))
function loadMore(){ visibleCount.value += 10 }
function openModal(){}; function closeModal(){}; function submitReview() {}
const showModal = ref(false); const rating = ref(0); const hoverRating = ref(0);
const reviewText = ref(''); const errorMsg = ref(''); const MIN_LEN = 20; const MAX_LEN = 500;
const canSubmit = computed(() => false); const selectedRatingText = computed(()=>'');

function fillPercent(){ return 0 } function starAria(){ return '' }
function onHoverMove(){} function setRatingFromMouse(){} function setRatingFromTouch(){}
const editingId = ref(null); const editText = ref(''); const editError = ref('');
function startEdit(){} function cancelEdit(){} function saveEdit(){} function deleteReview(){}

/* ========= API 공통 ========= */
const API_BASE =
  import.meta.env.VITE_API_BASE ||
  (import.meta.env.DEV ? 'http://localhost:8080/api/v1'
                       : 'https://j13e201.p.ssafy.io/api/v1')

const getAuthHeaders = () => {
  const token = localStorage.getItem('accessToken')
  return token ? { Authorization: `Bearer ${token}` } : {}
}

/* ========= 유사 추천 옵션(쿼리 파라미터) ========= */
const similarOpts = reactive({
  top_k: 5,
  use_mmr: false,
  enforce_same_type: false,
})

/* ========= 유사 추천 상태 ========= */
const loadingSimilar = ref(false)
const similarError = ref('')

/* ========= 유사 추천 호출 ========= */
async function fetchSimilar(baseWineId) {
  if (!baseWineId) { wines.value = []; return }
  loadingSimilar.value = true
  similarError.value = ''
  try {
    const { data } = await axios.get(
      `${API_BASE}/wine-recommendations/wines/${baseWineId}/similar`,
      {
        headers: getAuthHeaders(),
        params: {
          top_k: similarOpts.top_k,
          use_mmr: similarOpts.use_mmr,
          enforce_same_type: similarOpts.enforce_same_type,
        },
        withCredentials: true,
      }
    )
    const items = data?.data?.items ?? []
    wines.value = items.map(it => ({
      id: it.wine_id,
      name: it.name,
      type: toKoType(it.type),
      price: it.price ?? 0,
      rating: Number(it.rating ?? 0),
      image: it.img_url || '',
      rank: it.rank,
      finalScore: it.final_score,
    }))
  } catch (e) {
    console.error('유사 와인 추천 실패:', e?.response?.status, e?.response?.data || e)
    wines.value = []
    similarError.value = '비슷한 와인을 불러오지 못했습니다.'
  } finally {
    loadingSimilar.value = false
  }
}

/* ========= 상세 API 호출 ========= */
async function fetchWineDetail() {
  if (!wineId.value) return
  loading.value = true
  loadError.value = ''
  try {
    const { data } = await axios.get(`${API_BASE}/wines/${wineId.value}`, {
      headers: getAuthHeaders(),
      withCredentials: true,
    })

    const res = data?.result
    const w = res?.wine
    if (!w) throw new Error('no wine')

    wine.id          = w.id
    wine.name        = w.name
    wine.imgUrl      = w.imgUrl || ''
    wine.rating      = Number(w.expertRating ?? 0) || null
    wine.price       = w.price ?? 0
    wine.description = w.description ?? ''
    wine.abv         = w.abv ?? null
    wine.country     = w.country || ''
    wine.region      = w.region || ''
    wine.grapes      = w.grapes || ''
    wine.vintage     = w.vintage ?? null
    wine.type        = w.type || ''
    wine.liked       = !!w.liked
    wine.winery      = w.winery || ''

    wine.features = {
      당도:  Math.max(1, Math.min(5, Math.round((Number(w.sweet)  || 0) / 20))),
      산도:  Math.max(1, Math.min(5, Math.round((Number(w.acidic) || 0) / 20))),
      바디:  Math.max(1, Math.min(5, Math.round((Number(w.bold)   || 0) / 20))),
      탄닌:  Math.max(1, Math.min(5, Math.round((Number(w.tannic) || 0) / 20))),
    }
    wine.aromas      = Array.isArray(w.notes)    ? w.notes    : []
    wine.foodPairing = Array.isArray(w.pairings) ? w.pairings : []

    // ★ 상세 응답의 similar 사용 ➜ 전용 추천 API 호출
    fetchSimilar(wine.id)
  } catch (e) {
    console.error('와인 상세 API 실패:', e?.response?.status, e?.response?.data || e)
    loadError.value = '와인 정보를 불러오지 못했습니다.'
  } finally {
    loading.value = false
  }
}

onMounted(fetchWineDetail)
watch(() => route.params.id, fetchWineDetail)

// 옵션 바뀌면 같은 base_wine으로 재조회
watch(similarOpts, () => {
  if (wine.id) fetchSimilar(wine.id)
}, { deep: true })

/* ========= 병/박스 크기 제어용 ========= */
const imageBoxW   = ref('380px')
const imageBoxH   = ref('580px')
const bottleMaxH  = ref('460px')
const bottleMaxW  = ref('160px')
</script>

<!-- 기존 CSS 연결 -->
<style scoped src="../styles/WineDetail.css"></style>

<!-- 페이지 전역 소소한 보정 -->
<style>
.meta { color:#666; margin:6px 0 12px; font-size:0.95rem; }
.error-msg { color:#c00; margin: 6px 0 12px; font-size: 0.92rem; }
</style>
