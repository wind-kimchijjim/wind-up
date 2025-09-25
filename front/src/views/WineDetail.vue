<template>
  <div class="wine-page">
    <!-- ===== 상단 2열: 이미지 / 본문+스펙 ===== -->
    <section class="top-grid">
      <!-- 1) 왼쪽: 와인 이미지 -->
      <div class="col image-col">
        <div class="image-box" ref="imageBoxRef">
          <button
            class="like-btn detail"
            :class="{ liked }"
            @click.stop="toggleLike"
            :aria-label="liked ? '관심 해제' : '관심 등록'"
          >
            <span v-if="liked" class="heart">❤️</span>
            <span v-else class="heart-outline">♡</span>
          </button>
          <img
            :src="wine.imgUrl ? wine.imgUrl.replace('_x300', '_x600') : wineImage"
            alt="wine bottle"
          />
        </div>
      </div>

      <!-- 2) 오른쪽: 본문 + 스펙 -->
      <div class="col content-col">
        <div class="breadcrumbs">
          <span :class="['pill', typeClass]">{{ typeKo }}</span>
          <span class="country">
            <img :src="franceFlag" alt="" class="flag" />
            {{ wine.country }}<template v-if="wine.region"> ({{ wine.region }})</template>
          </span>
        </div>

        <h1 class="title">{{ wine.name }}</h1>

        <!-- 메타 한 줄: 와이너리 · 지역,국가 · 빈티지 -->
        <p class="meta bleed">
          {{ wine.winery || 'Unknown Winery' }}
          <template v-if="wine.region || wine.country">
            · {{ [wine.region, wine.country].filter(Boolean).join(', ') }}
          </template>
          <template v-if="wine.vintage"> · {{ wine.vintage }}</template>
        </p>

        <!-- 상단 별점: 서버값/리뷰평균 없으면 회색 + '평가 대기중' -->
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

        <!-- desc 아래부터 2열: desc/feature는 양 열 전체, 그 아래는 좌/우 -->
        <div class="content-two-col">
          <!-- 양 열 전체: 설명 -->
          <p class="desc bleed">
            {{ wine.description || '설명이 없습니다.' }}
          </p>

          <!-- 양 열 전체: 특징 한 줄 -->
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
            <!-- 아로마 아이콘 그리드 -->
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

            <!-- 음식매칭 아이콘 그리드 -->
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
        <!-- /content-two-col -->
      </div>
    </section>

    <!-- ===== 비슷한 와인 ===== -->
    <section class="similar-wrap" ref="similarRef">
      <div class="similar-inner" ref="similarInnerRef">
        <h4 class="similar-title">이 와인과 비슷한 와인</h4>
        <div class="cards detail-cards">
          <WineCard
            v-for="w in wines.slice(0, 5)"
            :key="w.id"
            v-bind="w"
            :clickable="true"
            :show-button="false"
            @click="$router.push({ name:'WineDetail', params:{ id:w.id } })"
          />
        </div>
      </div>
    </section>

    <!-- ===== 하단: 리뷰 (샘플) ===== -->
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
import franceFlag from '@/assets/Country/France.png'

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
  rating: null,          // expertRating (0~5)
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
  winery: '',            // ✅ 추가: 와이너리
})

/* ========= 타입/클래스 ========= */
const TYPE_KO = { Red:'레드', White:'화이트', Rose:'로제', Sparkling:'스파클링', Dessert:'디저트', Fortified:'주정강화' }
const typeKo = computed(() => TYPE_KO[wine?.type] ?? wine?.type ?? '')
const typeClass = computed(() => {
  switch (typeKo.value) {
    case '레드':       return 'red'
    case '화이트':     return 'white'
    case '로제':       return 'rose'
    case '스파클링':   return 'sparkling'
    case '디저트':     return 'dessert'
    case '주정강화':   return 'fortified'
    default:           return ''
  }
})

/* ========= 좋아요 (로컬) ========= */
const liked = ref(false)
const likeKey = computed(() => `like:detail:${wine?.id ?? wine?.name ?? 'unknown'}`)
onMounted(() => { try { liked.value = localStorage.getItem(likeKey.value) === '1' } catch {} })
watch(liked, v => { try { localStorage.setItem(likeKey.value, v ? '1' : '0') } catch {} })
function toggleLike() { liked.value = !liked.value }

/* ========= 아로마/음식 아이콘 매핑 (assets/detail/...) ========= */
const DEFAULT_ICON = new URL('@/assets/detail/default.png', import.meta.url).href

// 아로마 (assets/detail/aromas)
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

// 음식매칭 (assets/detail/pairings)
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

/* === UI용 리스트 === */
const aromasUi = computed(() =>
  (wine.aromas || []).map(k => ({
    key: k,
    ko: k,
    koHint: '',
    iconUrl: AROMA_ICON_MAP[k] || DEFAULT_ICON,
  }))
)

const pairingsUi = computed(() =>
  (wine.foodPairing || []).map(k => ({
    key: k,
    ko: k,
    koHint: '',
    iconUrl: PAIRING_ICON_MAP[k] || DEFAULT_ICON,
  }))
)

/* ========= 비슷한 와인 카드 ========= */
const wines = ref([])

/* ========= 별점/피처 ========= */
const to5 = v => Math.max(1, Math.min(5, Math.round((Number(v) || 0) / 20)))

const displayScore = computed(() => {
  const v = Number(wine.rating)
  return Number.isFinite(v) ? Math.min(5, Math.max(0, v)) : null
})
const hasScore = computed(() => displayScore.value != null)

/* ========= 레이아웃 정렬 (기존 유지) ========= */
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

/* ========= 리뷰 (샘플; 로직 미구현) ========= */
const sortBy = ref('latest')
const reviews = ref([])
const visibleCount = ref(10)
const sortedReviews = computed(() => reviews.value)
const displayedReviews = computed(() => sortedReviews.value.slice(0, visibleCount.value))
function loadMore(){ visibleCount.value += 10 }
function openModal(){}; function closeModal(){}; function submitReview() {}
const showModal = ref(false); const rating = ref(0); const hoverRating = ref(0);
const reviewText = ref(''); const errorMsg = ref(''); const MIN_LEN = 20; const MAX_LEN = 500;
const canSubmit = computed(() => false); const selectedRatingText = computed(()=>'');
function fillPercent(){ return 0 } function starAria(){ return '' }
function onHoverMove(){} function setRatingFromMouse(){} function setRatingFromTouch(){}
const editingId = ref(null); const editText = ref(''); const editError = ref('');
function startEdit(){} function cancelEdit(){} function saveEdit(){} function deleteReview(){}

/* ========= 상세 API 호출 ========= */
async function fetchWineDetail() {
  if (!wineId.value) return
  loading.value = true
  loadError.value = ''
  try {
    const API_BASE = 'https://j13e201.p.ssafy.io/api/v1'
    const token = localStorage.getItem('accessToken')
    const headers = token ? { Authorization: `Bearer ${token}` } : {}

    const { data } = await axios.get(`${API_BASE}/wines/${wineId.value}`, {
      headers, withCredentials: true,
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
    wine.winery      = w.winery || ''          // ✅ 매핑 추가

    wine.features = {
      당도:  to5(w.sweet),
      산도:  to5(w.acidic),
      바디:  to5(w.bold),
      탄닌:  to5(w.tannic),
    }
    wine.aromas      = Array.isArray(w.notes)    ? w.notes    : []
    wine.foodPairing = Array.isArray(w.pairings) ? w.pairings : []

    wines.value = (res?.similar || []).map(s => ({
      id: s.id,
      name: s.name,
      type: TYPE_KO[s.type] ?? s.type,
      rating: Number(s.expertRating ?? 0),
      price: s.price ?? 0,
      image: s.imgUrl || '',
    }))
  } catch (e) {
    console.error('와인 상세 API 실패:', e?.response?.status, e?.response?.data || e)
    loadError.value = '와인 정보를 불러오지 못했습니다.'
  } finally {
    loading.value = false
  }
}

onMounted(fetchWineDetail)
watch(() => route.params.id, fetchWineDetail)
</script>

<style scoped src="../styles/WineDetail.css"></style>

<style scoped>
/* 메타 한 줄 */
.meta { color:#666; margin:6px 0 12px; font-size:0.95rem; }
</style>
