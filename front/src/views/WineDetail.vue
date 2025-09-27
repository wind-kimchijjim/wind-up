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

          <!-- 병 이미지 -->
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

    <!-- ===== 비슷한 와인 (메인페이지 카드 틀과 동일) ===== -->
    <section class="similar-wrap" ref="similarRef">
      <div class="similar-inner" ref="similarInnerRef">
        <h4 class="similar-title">이 와인과 비슷한 와인</h4>

        <p v-if="loadingSimilar" class="meta">비슷한 와인 불러오는 중…</p>
        <p v-if="similarError" class="error-msg">{{ similarError }}</p>

        <div class="wine-card-list">
          <WineCard
            v-for="w in wines"
            :key="w.id"
            :id="w.id"
            :name="w.name"
            :type="w.type"
            :rating="w.rating"
            :price="w.price"
            :img-url="w.imgUrl"
            :vintage="w.vintage"
            :clickable="true"
            :show-button="false"
            @click="$router.push({ name:'WineDetail', params:{ id:w.id } })"
          />
        </div>
      </div>
    </section>

    <!-- ===== 리뷰 ===== -->
    <section class="reviews-wrap">
      <div class="reviews-header">
        <h3>All Reviews <small>({{ reviews.length }})</small></h3>
        <div class="reviews-actions">
          <select v-model="sortBy" aria-label="sort reviews">
            <option value="latest">최신순</option>
            <option value="rating_desc">평점 높은 순</option>
            <option value="rating_asc">평점 낮은 순</option>
          </select>
          <button class="btn" type="button" @click.stop.prevent="openModal" :disabled="!!myReviewId" >Write a Review</button>
        </div>
      </div>

      <ul class="review-list">
        <li v-for="r in reviews" :key="r.id" class="review-card">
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

      <div class="reviews-footer" v-if="hasNext">
        <button class="btn ghost" type="button" @click="loadMoreReviews">Load More Reviews</button>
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

// 국기 이미지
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
  const MAP = { red:'레드', white:'화이트', rose:'로제', sparkling:'스파클링', dessert:'디저트', fortified:'주정강화' }
  return MAP[norm] ?? (t || '')
}
const typeKo = computed(() => toKoType(wine?.type))
const typeClassForStyle = computed(() => typeKo.value || '')

/* ========= 좋아요 ========= */
const liked = ref(false)
watch(() => wine.liked, (v) => { if (v !== undefined) liked.value = v }, { immediate: true })

async function toggleLike() {
  try {
    const token = localStorage.getItem('accessToken')
    if (!token) { alert('로그인이 필요합니다.'); return }
    const { likeWine, unlikeWine } = await import('@/services/wineLikeService.js')
    const next = !liked.value
    if (next) await likeWine(wine.id); else await unlikeWine(wine.id)
    liked.value = next
    wine.liked = next
  } catch (e) {
    console.error('좋아요 처리 실패:', e)
    alert('좋아요 처리에 실패했습니다.')
  }
}
// 내 리뷰 id/객체
const myReview = computed(() => reviews.value.find(r => r.mine) || null)
const myReviewId = computed(() => myReview.value?.id ?? null)
const maskAuth = (h) => {
  if (!h) return h
  const c = { ...h }
  if (c.Authorization) c.Authorization = 'Bearer *****'
  return c
}

axios.interceptors.request.use((config) => {
  console.log(
    `[REQ] ${config.method?.toUpperCase()} ${config.url}`,
    '\nheaders:', maskAuth(config.headers),
    '\nbody:', config.data
  )
  return config
})

axios.interceptors.response.use(
  (res) => {
    console.log(
      `[RES] ${res.config.method?.toUpperCase()} ${res.config.url} -> ${res.status}`,
      '\nbody:', res.data
    )
    return res
  },
  (err) => {
    const res = err?.response
    console.log(
      `[ERR] ${res?.config?.method?.toUpperCase()} ${res?.config?.url} -> ${res?.status}`,
      '\nresp:', res?.data
    )
    return Promise.reject(err)
  }
)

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

/* ========= API 공통 ========= */
const API_BASE = '/api/v1'
const getAuthHeaders = () => {
  const token = localStorage.getItem('accessToken')
  return token ? { Authorization: `Bearer ${token}` } : {}
}

/* ========= 유사 추천 상태 ========= */
const loadingSimilar = ref(false)
const similarError = ref('')

/* ========= 상세 API 호출 (유사 와인 포함) ========= */
async function fetchWineDetail() {
  if (!wineId.value) return
  loading.value = true
  loadError.value = ''
  loadingSimilar.value = true
  similarError.value = ''

  try {
    const { data } = await axios.get(`${API_BASE}/wines/${wineId.value}`, {
      headers: getAuthHeaders(),
      withCredentials: true,
    })

    const res = data?.result
    const w = res?.wine
    if (!w) throw new Error('no wine')

    // 상세 채우기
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

    // similar 1차 매핑
    const similar = Array.isArray(res?.similar) ? res.similar : []
    wines.value = similar.map(s => ({
      id: s.id,
      name: s.name,
      type: toKoType(s.type),
      rating: Number(s.expertRating ?? 0),
      price: s.price ?? 0,
      imgUrl: s.imgUrl || '',
      vintage: s.vintage == null ? null : String(s.vintage),
    }))

    // 상세로 빈티지/이미지 보강
    await hydrateSimilar()

    // 리뷰 첫 페이지 로드
    await fetchReviews(true)
  } catch (e) {
    console.error('와인 상세 API 실패:', e?.response?.status, e?.response?.data || e)
    loadError.value = '와인 정보를 불러오지 못했습니다.'
    similarError.value = '비슷한 와인을 불러오지 못했습니다.'
    wines.value = []
    // 리뷰도 초기화
    reviews.value = []
    hasNext.value = false
    nextCursor.value = null
  } finally {
    loading.value = false
    loadingSimilar.value = false
  }
}

/* similar 보강: vintage / imgUrl 없을 때 상세 한번 더 호출 */
async function hydrateSimilar () {
  const headers = getAuthHeaders()
  const targets = wines.value
    .map((w, idx) => ({ w, idx }))
    .filter(({ w }) => !w.vintage || !w.imgUrl)

  await Promise.allSettled(
    targets.map(async ({ w, idx }) => {
      try {
        const { data } = await axios.get(`${API_BASE}/wines/${w.id}`, {
          headers,
          withCredentials: true,
        })
        const dw = data?.result?.wine
        if (!dw) return
        wines.value[idx] = {
          ...wines.value[idx],
          vintage: wines.value[idx].vintage || (dw.vintage == null ? 'NV' : String(dw.vintage)),
          imgUrl: wines.value[idx].imgUrl || dw.imgUrl || '',
          type: wines.value[idx].type || toKoType(dw.type),
          price: wines.value[idx].price ?? dw.price ?? 0,
          rating: wines.value[idx].rating || Number(dw.expertRating ?? 0),
        }
      } catch (_) { /* 개별 실패는 무시 */ }
    })
  )
}

/* ========= 리뷰 ========== */
const REV_LIMIT = 10
const sortBy = ref('latest')              // latest | rating_desc | rating_asc
const reviews = ref([])                   // 렌더 배열
const nextCursor = ref(null)              // 서버 커서
const hasNext = ref(false)                // 다음 페이지 여부

// 작성 모달 상태
const showModal = ref(false)
const rating = ref(0)
const hoverRating = ref(0)
const reviewText = ref('')
const errorMsg = ref('')
const MIN_LEN = 20
const MAX_LEN = 2000

// 인라인 수정 상태
const editingId = ref(null)
const editText = ref('')
const editError = ref('')

const mapSort = computed(() => {
  switch (sortBy.value) {
    case 'rating_desc': return 'rating,desc'
    case 'rating_asc':  return 'rating,asc'
    default:            return 'createdAt,desc'
  }
})

function mapApiReview(item){
  const id = item?.reviewId ?? item?.id
  const author = item?.user?.nickname ?? item?.author ?? '익명'
  const created = item?.createdAt ?? item?.updatedAt ?? null
  const date = created ? new Date(created).toLocaleDateString('ko-KR') : ''
  return {
    id,
    author,
    rating: Number(item?.rating ?? 0),
    content: item?.content ?? '',
    date,
    mine: !!item?.mine
  }
}

async function fetchReviews(reset = false){
  try{
    const headers = getAuthHeaders()
    const params = {
      limit: REV_LIMIT,
      sort: mapSort.value,
    }
    if (!reset && nextCursor.value) params.cursor = nextCursor.value

    const { data } = await axios.get(`${API_BASE}/wines/${wineId.value}/reviews`, {
      headers,
      params,
      withCredentials: true,
    })

    // 두 형태 모두 대응: {status, data:{items}} | {result:{items}}
    const bag = data?.data ?? data?.result ?? data
    const items = Array.isArray(bag) ? bag : (bag?.items ?? [])
    const mapped = items.map(mapApiReview)

    if (reset){
      reviews.value = mapped
    } else {
      reviews.value = reviews.value.concat(mapped)
    }

    nextCursor.value = bag?.nextCursor ?? null
    hasNext.value = !!bag?.hasNext
  }catch(e){
    console.error('리뷰 불러오기 실패:', e?.response?.status, e?.response?.data || e)
  }
}

async function loadMoreReviews(){
  if (!hasNext.value) return
  await fetchReviews(false)
}

watch(sortBy, () => {
  // 정렬 변경 시 커서 초기화 후 새로 로드
  nextCursor.value = null
  hasNext.value = false
  fetchReviews(true)
})

function openModal(){
  const token = localStorage.getItem('accessToken')
  if (!token){ alert('로그인이 필요합니다.'); return }

    // ✅ 이미 작성한 리뷰가 있으면 모달 대신 인라인 수정으로 전환
  const mine = myReview.value
  if (mine){
    startEdit(mine)
    return
  }

  rating.value = 0
  hoverRating.value = 0
  reviewText.value = ''
  errorMsg.value = ''
  showModal.value = true
}
function closeModal(){
  showModal.value = false
  errorMsg.value = ''
}

const reviewTextTrim = computed(() => reviewText.value.trim())
const canSubmit = computed(() =>
  rating.value >= 1 && rating.value <= 5 &&
  reviewTextTrim.value.length >= MIN_LEN &&
  reviewTextTrim.value.length <= MAX_LEN
)

// 별점(모달) 인터랙션 – 정수만 지원
function fillPercent(i){
  const base = hoverRating.value || rating.value
  return i <= base ? 100 : 0
}
function starAria(i){ return `${i}점` }
function onHoverMove(_, i){ hoverRating.value = i }
function setRatingFromMouse(_, i){ rating.value = i }
function setRatingFromTouch(_, i){ rating.value = i }
const selectedRatingText = computed(() => rating.value ? `${rating.value} / 5` : '별점을 선택하세요')

async function submitReview(){
  try{
    errorMsg.value = ''
    if (!canSubmit.value) return

    const headers = { ...getAuthHeaders(), 'Content-Type':'application/json' }
    // 서버가 정수 1~5를 기대할 수 있으니 안전하게 정수로 보냄
    const ratingInt = Math.max(1, Math.min(5, Math.round(Number(rating.value || 0))))
    const body = { rating: ratingInt, content: reviewText.value.trim() }

    const { data } = await axios.post(`${API_BASE}/wines/${wineId.value}/reviews`, body, {
      headers, withCredentials: true
    })

    const result = data?.result ?? data?.data ?? data
    if (result){
      const created = {
        id: result.id ?? result.reviewId,
        author: result.author ?? '나',
        rating: Number(result.rating ?? ratingInt),
        content: result.content ?? body.content,
        date: (result.createdAt
          ? new Date(result.createdAt).toLocaleDateString('ko-KR')
          : new Date().toLocaleDateString('ko-KR')),
        mine: true
      }
      reviews.value = [created, ...reviews.value]
    }
    closeModal()
  } catch(e){
    const st = e?.response?.status
    if (st === 409) {
      errorMsg.value = '이미 이 와인에 작성한 리뷰가 있어요. 아래 “수정”을 사용해 주세요.'
      return
    }
    errorMsg.value = e?.response?.data?.message || '리뷰 등록 중 오류가 발생했습니다.'
  }
}


// 인라인 수정
function startEdit(r){
  editingId.value = r.id
  editText.value = r.content
  editError.value = ''
}
function cancelEdit(){
  editingId.value = null
  editText.value = ''
  editError.value = ''
}
async function saveEdit(id){
  try{
    editError.value = ''
    if (editText.value.length < MIN_LEN || editText.value.length > MAX_LEN){
      editError.value = `본문은 ${MIN_LEN}~${MAX_LEN}자 입니다.`
      return
    }
    const headers = { ...getAuthHeaders(), 'Content-Type':'application/json' }
    // 수정은 내용만!
    const body = { content: editText.value.trim() }

    const { data } = await axios.patch(`${API_BASE}/wines/${wineId.value}/reviews/${id}`, body, {
      headers, withCredentials: true
    })

    const result = data?.result ?? data?.data ?? null
    const idx = reviews.value.findIndex(r => r.id === id)
    if (idx !== -1){
      reviews.value[idx] = {
        ...reviews.value[idx],
        content: result?.content ?? body.content,
        rating: result?.rating != null ? Number(result.rating) : reviews.value[idx].rating,
        date: result?.createdAt
          ? new Date(result.createdAt).toLocaleDateString('ko-KR')
          : reviews.value[idx].date
      }
    }
    cancelEdit()
  }catch(e){
    editError.value = e?.response?.data?.message || '수정 중 오류가 발생했습니다.'
  }
}


async function deleteReview(id){
  try{
    const headers = getAuthHeaders()
    await axios.delete(`${API_BASE}/wines/${wineId.value}/reviews/${id}`, {
      headers, withCredentials: true
    })
    reviews.value = reviews.value.filter(r => r.id !== id)
  }catch(e){
    alert(e?.response?.data?.message || '삭제 중 오류가 발생했습니다.')
  }
}

onMounted(fetchWineDetail)
watch(() => route.params.id, fetchWineDetail)

/* ========= 병/박스 크기 제어용 ========= */
const imageBoxW   = ref('380px')
const imageBoxH   = ref('580px')
const bottleMaxH  = ref('460px')
const bottleMaxW  = ref('160px')
</script>

<style scoped>
:root {
  --imageBoxW: 380px;
  --imageBoxH: 560px;
  --imageShiftX: 24px;
  --bottleMaxH: 460px;
  --bottleMaxW: 160px;
}

.wine-page { max-width: 1440px; margin: 0 auto; padding: 100px 12px 80px 40px; }
.top-grid { display: grid; grid-template-columns: fit-content(480px) 1fr; gap: 32px; align-items: start; margin-left: -12px; margin-right: 12px; }
.col { min-width: 0; }

/* 이미지 영역 */
.image-col { display: flex; justify-content: flex-start; }
.image-box{
  background:#fff;
  padding-block:32px;
  padding-inline:48px;
  box-sizing:border-box;
  border-radius:16px;
  box-shadow:0 4px 12px rgba(0,0,0,.08);

  width: var(--imageBoxW);
  min-width: var(--imageBoxW);
  height: var(--imageBoxH);
  display:flex; align-items:center; justify-content:center;

  margin-left: var(--imageShiftX);
  flex: 0 0 var(--imageBoxW);

  position: relative;
}
.image-box img{ max-width:100%; max-height:100%; object-fit:contain; display:block; }
.image-box > img.bottle{ max-height: var(--bottleMaxH); max-width: var(--bottleMaxW); object-fit: contain; }

/* 본문 상단 */
.content-col { margin-left: 0px; }
.breadcrumbs { display: flex; gap: 10px; color: #000; margin-bottom: 0px; }

.pill{
  display:inline-block;
  padding:2px 10px;
  border-radius:12px;
  font-size:0.9rem;
  font-weight:700;
  line-height:1;
  border:1.5px solid transparent;
  letter-spacing:-1px;
  font-family: 'ONEMobileOTFRegular', sans-serif;
}
.pill.red, .pill.레드 { background:#a80000; color:#fff; border-color:#a80000; }
.pill.white, .pill.화이트 { background:#fff; color:#222; border-color:#eee; }
.pill.rose, .pill.로제 { background:#ffc6c6; color:#222; border-color:#ffc6c6; }
.pill.sparkling, .pill.스파클링 { background:#ffeccc; color:#222; border-color:#ffeccc; }
.pill.dessert, .pill.디저트 { background:#43a2e4; color:#fff; border-color:#43a2e4; }
.pill.fortified, .pill.주정강화 { background:#232e7a; color:#fff; border-color:#232e7a; }

.title { font-size: 32px; font-weight: 800; margin: 4px 0 8px; }

/* 상단 별점 */
.rating-row { display: flex; align-items: center; gap: 6px; margin-bottom: 6px; }
.rating-row .stars { display: flex; gap: 2px; }
.rating-row .star { font-size: 22px; color: #ddd; }
.rating-row .star.on { color: #ffb400; }
.rating-row .score { font-size: 16px; font-weight: 600; color: #333; }
.rating-row.is-empty .star.on { color: #ddd; }
.rating-row.is-empty .score { color: #9b9b9b; font-weight: 400; }

.price { font-size: 20px; font-weight: 600; margin: 12px 0; }
.desc { color: #444; line-height: 1.6; margin: 0; }

/* desc 아래 2열 */
.content-two-col{
  display: grid;
  grid-template-columns: 1fr 260px;
  grid-template-areas:
    "desc desc"
    "features features"
    "left specs";
  column-gap: 24px;
  align-items: start;
  min-height: var(--imageBoxH);
  margin-top: 0;
}
.desc.bleed{ grid-area: desc; }
.features-clip.bleed{ grid-area: features; }

.left-col{ grid-area: left; display: flex; flex-direction: column; gap: 14px; }
.specs-card{
  grid-area: specs; background: #fff; border: 1px solid #efe9df; border-radius: 12px; padding: 5px 15px; position: static; margin-top: 0;
}
.specs { list-style: none; padding: 0; margin: 0; }
.specs li{
  display: flex; align-items: center; gap: 12px;
  padding: 1px 0;
  border-bottom: 1px solid #f0f0f0;
}
.specs li:last-child { border-bottom: none; }
.specs li > span{ color:#6b6b6b; flex: 0 0 72px; white-space: nowrap; word-break: keep-all; }
.specs li > b{
  color:#2c2c2c;
  flex: 1 1 auto;
  text-align: right;
  line-height: 1.25;
  overflow-wrap: anywhere;
  word-break: break-word;
  hyphens: auto;
  align-self: center;
}
.specs li{ min-height: 44px; }

/* 특징 (가로 한줄) */
.features-clip{ position: relative; width: 100%; }
.features-row{
  display: flex; flex-wrap: nowrap; white-space: nowrap;
  gap: clamp(80px, 10vw, 280px);
  margin-top: 20px; margin-bottom: 20px;
}
.feature { display: flex; align-items: center; gap: 8px; }
.feature .label { font-weight: 700; }
.dots { display: flex; gap: 7px; }
.dot { width: 14px; height: 14px; border-radius: 100%;}

/* similar 제목 */
.similar-wrap { margin-top: 10px; }
.similar-inner { margin-left: 0; }
.similar-title{ margin: 6px 0 20px; font-size: 16px; color: #6b5c45; font-weight: 700; }

/* ★ 메인 페이지 카드 틀 복붙 */
.wine-card-list {
  display: grid;
  grid-template-columns: repeat(5, minmax(220px, 1fr));
  gap: 16px;
  margin-top: 20px;
}
.wine-card-list :deep(.wine-card) {
  width: 220px;
  padding: 12px 18px 4px 18px;
  font-family: 'ONEMobileOTF', sans-serif;
}
.wine-card-list :deep(.name) {
  font-family: 'ONEMobileOTF', sans-serif;
  font-weight: bold;
  max-width: 180px !important;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.wine-card-list :deep(.vintage),
.wine-card-list :deep(.price),
.wine-card-list :deep(.rating),
.wine-card-list :deep(.pill) {
  font-family: 'ONEMobileOTF', sans-serif;
  font-weight: normal;
}
.wine-card-list :deep(.meta) { margin-top: 8px; }
.wine-card-list :deep(.name-row) { margin-top: 5px; }
.wine-card-list :deep(.price-row) { margin-top: 4px; margin-bottom: 0; }

/* 모달 / 리뷰 등 나머지 스타일 */
.modal-overlay{ position: fixed; inset: 0; display: flex; align-items: center; justify-content: center; background: rgba(0,0,0,.34); z-index: 9999; padding: 20px; }
.modal-card{ background: #fff; width: 100%; max-width: 560px; border-radius: 16px; box-shadow: 0 10px 30px rgba(0,0,0,.18); border: 1px solid #efe9df; outline: none; display: flex; flex-direction: column; max-height: 80vh; overflow: auto; box-sizing: border-box; }
.modal-header{ display: flex; justify-content: space-between; align-items: center; padding: 16px 18px; border-bottom: 1px solid #f1ede6; }
.modal-header h3{ margin: 0; font-size: 20px; }
.modal-close{ background: transparent; border: 0; font-size: 20px; cursor: pointer; line-height: 1; }
.modal-body{ padding: 16px 18px; display: grid; gap: 14px; box-sizing: border-box; }
.modal-footer{ display: flex; justify-content: flex-end; gap: 10px; padding: 14px 18px; border-top: 1px solid #f1ede6; }
.rating-label{ font-weight: 700; color: #6b5c45; }
.stars-wrap{ display: flex; align-items: center; gap: 8px; }
.rating-input{ display: flex; gap: 0; }
.star-btn{ background: transparent; border: 0; padding: 0 3px; cursor: pointer; line-height: 1; width: 32px; height: 32px; }
.star-stack{ position: relative; display: inline-block; width: 32px; height: 32px; }
.star-base,.star-fill{ position: absolute; inset: 0; font-size: 28px; line-height: 32px; text-align: center; pointer-events: none; }
.star-base{ color: #ddd; }
.star-fill{ color: #ffb400; width: 0; overflow: hidden; white-space: nowrap; transition: width .08s linear; will-change: width; }
.rating-text{ display: inline-block; height: 32px; line-height: 32px; font-size: 14px; font-weight: 700; color: #333; margin-left: 4px; }

.reviews-wrap{ margin-top: 42px; }
.reviews-header{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
.reviews-header h3{ font-size: 20px; margin: 0; }
.reviews-header h3 small{ color: #888; font-weight: 400; }
.reviews-actions{ display: flex; gap: 10px; align-items: center; }
.reviews-actions select{ height: 36px; border-radius: 8px; border: 1px solid #e5e2db; padding: 0 10px; background: #fff; }
.btn{ height: 36px; padding: 0 14px; border-radius: 10px; border: 1px solid #1d1d1f; background: #1d1d1f; color: #fff; font-weight: 600; cursor: pointer; }
.btn:disabled{ opacity: .4; cursor: not-allowed; }
.btn.ghost{ background: #fff; color: #1d1df; border-color: #d8d4cc; }

.review-list{ list-style: none; padding: 0; margin: 0; display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }
.review-card{ background: #fff; border: 1px solid #efe9df; border-radius: 14px; padding: 16px; }
.review-top{ display: flex; align-items: center; gap: 10px; margin-bottom: 8px; }
.stars .star{ color: #ddd; font-size: 18px; }
.stars .star.on{ color: #ffb400; }
.review-card .name{ color: #333; font-weight: 600; margin-left: auto; }
.review-actions{ display: flex; gap: 6px; margin-left: 8px; }
.icon-btn{ background: #faf9f6; border: 1px solid #e7e2d7; color: #333; font-size: 12px; padding: 4px 8px; border-radius: 8px; cursor: pointer; }
.icon-btn:hover{ background: #f1eee7; }
.icon-btn.danger{ border-color: #f0d2cf; color: #b44a43; background: #fff7f6; }
.icon-btn.danger:hover{ background: #ffeceb; }
.review-card .content{ color: #444; line-height: 1.6; margin: 6px 0 10px; }
.review-card .date{ color: #8b8b8b; font-size: 12px; }

.review-edit-textarea{
  width: 100%; max-width: 100%; box-sizing: border-box; resize: none; min-height: 90px;
  border-radius: 10px; border: 1px solid #e5e1d8; padding: 10px 12px; background: #fff; font-size: 14px; color: #2d2d2d;
}
.review-edit-textarea:focus{ outline: none; border-color: #d0c8ba; box-shadow: 0 0 0 3px rgba(208,200,186,.25); }
.edit-help{ display: flex; justify-content: space-between; align-items: center; font-size: 12px; margin-top: 6px; }
.edit-actions{ display: flex; gap: 8px; margin-top: 10px; }
.reviews-footer{ display: flex; justify-content: center; margin-top: 18px; }

/* 반응형 */
@media (max-width: 1200px){
  :root{ --imageBoxW: 340px; --imageBoxH: 540px; --bottleMaxH: 430px; --bottleMaxW: 150px; }
  .wine-card-list{ grid-template-columns: repeat(3, minmax(200px,1fr)); }
}
@media (max-width: 1024px){
  :root{ --imageBoxW: 300px; --imageBoxH: 520px; --bottleMaxH: 400px; --bottleMaxW: 140px; }
  .content-two-col{
    grid-template-columns: 1fr;
    grid-template-areas: "desc" "features" "left" "specs";
    min-height: auto;
  }
  .specs-card{ order: 2; margin-top: 8px; }
  .wine-card-list{ grid-template-columns: repeat(2, minmax(200px,1fr)); }
  .similar-inner { margin-left: 0 !important; }
}
@media (max-width: 480px){
  :root{ --imageBoxW: 86vw; --imageBoxH: 440px; --bottleMaxH: 360px; --bottleMaxW: 130px; }
  .wine-card-list{ grid-template-columns: 1fr; }
  .modal-card { max-width: 94vw; }
  .star-stack { width: 28px; height: 28px; }
  .star-base, .star-fill { font-size: 26px; line-height: 28px; }
  .rating-text { height: 28px; line-height: 28px; font-size: 13px; }
}

/* 특징 점 색상 단계 */
.wine-page .features-row .feature .dots > .dot{
  width: 14px; height: 14px; border-radius: 50%;
  background: transparent !important;
  border: 1px solid #d6d0c6 !important;
  box-sizing: border-box;
}
.wine-page .features-row .feature .dots > .dot.active { border: none !important; }
.wine-page .features-row .feature .dots > .dot.active:nth-child(1){ background: rgba(208,107,99,.25) !important; }
.wine-page .features-row .feature .dots > .dot.active:nth-child(2){ background: rgba(208,107,99,.45) !important; }
.wine-page .features-row .feature .dots > .dot.active:nth-child(3){ background: rgba(208,107,99,.65) !important; }
.wine-page .features-row .feature .dots > .dot.active:nth-child(4){ background: rgba(208,107,99,.85) !important; }
.wine-page .features-row .feature .dots > .dot.active:nth-child(5){ background: rgba(208,107,99,1) !important; }

/* 국기/국가 */
.country-flag{ width: 25px; height: 17px; object-fit: cover; flex-shrink: 0; margin-right: 6px; }

/* 하트 버튼 */
.like-btn.detail{
  position: absolute;
  top: 10px; right: 10px;
  width: 40px; height: 40px;
  display: grid; place-items: center;
  background: #fff;
  border: 1px solid #e6e0d6;
  border-radius: 50%;
  box-shadow: 0 4px 10px rgba(0,0,0,.06);
  cursor: pointer;
  z-index: 2;
}
.like-btn.detail:hover { transform: translateY(-1px); }
.like-btn.detail.liked { background: #fff6f5; border-color: #ffd9d4; }
.like-btn.detail .heart { font-size: 18px; line-height: 1; position: relative; top: -1px; }
.like-btn.detail .heart-outline { font-weight: 700; font-size: 20px; line-height: 1; position: relative; top: 0px; }

/* 반쪽 별 */
.rating-row .star { position: relative; display: inline-block; }
.rating-row .star.half { color: #ddd; }
.rating-row .star.half::before {
  content: '★';
  position: absolute;
  left: 0; top: 0;
  width: 50%;
  overflow: hidden;
  color: #ffb400;
}
.meta { color:#666; margin:6px 0 12px; font-size:0.95rem; }
.error-msg { color:#c00; margin: 6px 0 12px; font-size: 0.92rem; }

/* ===== 🔧 FIX: 아로마/음식 아이콘이 커지는 문제, 목록 점 표시 제거 ===== */
.left-col .icon-section .icon-grid{
  list-style: none;
  padding-bottom: 0;
  margin: 0;
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 26px 32px;
}
.left-col .icon-section .icon-grid > li{
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}
.left-col .icon-section .icon-grid .ico{
  width: 44px;
  height: 44px;
  object-fit: contain;
  margin-bottom: 8px;
  max-width: 100%;
}
@media (max-width:1200px){
  .left-col .icon-section .icon-grid{ grid-template-columns: repeat(3, 1fr); }
}
@media (max-width:768px){
  .left-col .icon-section .icon-grid{ grid-template-columns: repeat(2, 1fr); }
}
</style>
