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
          <img :src="wineImage" alt="wine bottle" />
        </div>
      </div>

      <!-- 2) 오른쪽: 본문 + 스펙 -->
      <div class="col content-col">
        <div class="breadcrumbs">
          <span class="pill">화이트</span>
          <span class="country">
            <img :src="franceFlag" alt="France" class="flag" />
            프랑스 (France)
          </span>
        </div>

        <h1 class="title">{{ wine.name }}</h1>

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
            {{ hasScore ? displayScore.toFixed(1) + '/5' : '평가 대기중' }}
          </span>
        </div>

        <div class="price">₩{{ wine.price.toLocaleString() }}</div>

        <!-- desc 아래부터 2열: desc/feature는 양 열 전체, 그 아래는 좌/우 -->
        <div class="content-two-col">
          <!-- 양 열 전체: 설명 -->
          <p class="desc bleed">
            {{ wine.description }}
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
              <li><span>알콜</span><b>13.5%</b></li>
              <li><span>생산지</span><b>Central Valley (Chile)</b></li>
              <li><span>품종</span><b>100% Zinfandel</b></li>
              <li><span>지역</span><b>Vinho de Portugal</b></li>
              <li><span>빈티지</span><b>2024</b></li>
            </ul>
          </aside>
        </div>
        <!-- /content-two-col -->
      </div>
    </section>

    <!-- ===== 비슷한 와인: 두 컬럼 전체(이미지박스 왼쪽과 수직 맞춤) ===== -->
   <section class="similar-wrap" ref="similarRef">
        <div class="similar-inner" ref="similarInnerRef">
          <h4 class="similar-title">이 와인과 비슷한 와인</h4>

          <!-- ✅ 홈과 동일한 카드 구조 -->
          <div class="wine-card-list">
            <div
              v-for="(w, idx) in winesSimilar"
              :key="w.id"
              class="wine-card"
              @click="goToWineDetail(w.id)"
            >
              <img :src="getWineImage(w)" class="wine-img" />
              <div class="wine-info">
                <div
                  class="wine-type-badge"
                  :class="{
                    red: w.type==='레드',
                    blue: w.type==='디저트',
                    yellow: w.type==='스파클링'
                  }"
                >
                  {{ w.type }}
                </div>
                <div class="wine-name">{{ w.name }}</div>
                <div class="wine-price">₩{{ w.price.toLocaleString() }}</div>
                <div class="wine-rating"><span class="star">★</span> {{ w.rating }}</div>
              </div>
            </div>
          </div>
        </div>
     </section>

    <!-- ===== 하단: 리뷰 ===== -->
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
import wineImage from '@/assets/chat_bot/sample.png'
import WineCard from '@/components/WineCard.vue'
import franceFlag from '@/assets/Country/France.png'
import { useRouter } from 'vue-router'   // ⬅ 추가
const router = useRouter()               // ⬅ 추가

// 기존 wines 배열 그대로 사용. 여기서 5개만 잘라서 사용
const winesSimilar = computed(() => wines.value.slice(0, 5))  // ⬅ 추가

function goToWineDetail(id){             // ⬅ 추가
  router.push(`/wines/${id}`)
}

// 타입별 이미지가 따로 없으면 메인 병 이미지(wineImage)로 폴백
function getWineImage(w){                // ⬅ 추가
  return w.image || wineImage
}

// === 좋아요(상세) 상태 ===
const liked = ref(false)
const likeKey = computed(() => `like:detail:${wine?.id ?? wine?.name ?? 'unknown'}`)

onMounted(() => { try { liked.value = localStorage.getItem(likeKey.value) === '1' } catch {} })
watch(liked, v => { try { localStorage.setItem(likeKey.value, v ? '1' : '0') } catch {} })

function toggleLike() { liked.value = !liked.value }

/* ====== 임시: 아이콘/번역 매핑 ====== */
// 모든 아이콘을 하나로 통일
const UNIFIED_ICON = new URL('@/assets/icons/red fruit.png', import.meta.url).href
const iconUrl = () => UNIFIED_ICON

// 13종 아로마(영→한)
const AROMA_MAP = {
  ageing: { ko: '숙성향', koHint: '견과·꿀·캐러멜' },
  'black fruit': { ko: '검은 과실 향', koHint: '블랙베리·블랙체리' },
  citrus: { ko: '시트러스 향', koHint: '레몬·자몽' },
  'dried fruit': { ko: '건과일 향' },
  earthy: { ko: '흙내음' },
  floral: { ko: '꽃 향' },
  oaky: { ko: '오크/바닐라 향' },
  'red fruit': { ko: '붉은 과실 향' },
  spices: { ko: '스파이스 향' },
  'tree fruit': { ko: '씨·핵과일 향' },
  tropical: { ko: '트로피컬 향' },
  vegetal: { ko: '허브/식물성 향' },
  yeasty: { ko: '효모/빵 향' },
}

// 음식 매칭(영→한)
const PAIRING_MAP = {
  poultry: { ko: '가금류' },
  shellfish: { ko: '조개·갑각류' },
  beef: { ko: '소고기' },
  pork: { ko: '돼지고기' },
  lamb: { ko: '양고기' },
  'rich fish (salmon, tuna etc)': { ko: '기름진 생선', koHint: '연어·참치' },
  'game (deer, venison)': { ko: '사냥고기' },
  vegetarian: { ko: '채식 요리' },
  'appetizers and snacks': { ko: '에피타이저·스낵' },
  'mild and soft cheese': { ko: '부드러운 치즈' },
  'cured meat': { ko: '가공육' },
  aperitif: { ko: '아페리티프' },
  'lean fish': { ko: '담백한 생선' },
  'mature and hard cheese': { ko: '숙성 경성 치즈' },
  pasta: { ko: '파스타' },
  veal: { ko: '송아지고기' },
  'spicy food': { ko: '매운 음식' },
  'blue cheese': { ko: '블루치즈' },
  'fruity desserts': { ko: '과일 디저트' },
  'sweet desserts': { ko: '달콤한 디저트' },
  "goat's milk cheese": { ko: '염소젖 치즈' },
  mushrooms: { ko: '버섯 요리' },
  'any junk food will do': { ko: '정크푸드' },
}

const norm = s => (s || '').toLowerCase().trim()

const aromasEn = computed(() =>
  (wine.aromas && wine.aromas.length ? wine.aromas : ['floral', 'tree fruit', 'citrus', 'spices'])
)           
const pairingsEn = computed(() =>
  (wine.foodPairing && wine.foodPairing.length
    ? wine.foodPairing
    : ['Rich fish (salmon, tuna etc)', 'Poultry', 'Pasta', 'Shellfish'])
)

const aromasUi = computed(() =>
  aromasEn.value.map(k => {
    const m = AROMA_MAP[norm(k)]
    return { key: norm(k), ko: m ? m.ko : k, koHint: m?.koHint || '', iconUrl: iconUrl() }
  })
)
const pairingsUi = computed(() =>
  pairingsEn.value.map(lbl => {
    const m = PAIRING_MAP[norm(lbl)]
    return { key: norm(lbl), ko: m ? m.ko : lbl, koHint: m?.koHint || '', iconUrl: iconUrl() }
  })
)

/* refs for alignment */
const imageBoxRef = ref(null)
const specsRef = ref(null)
const similarRef = ref(null)
const similarInnerRef = ref(null)

/* 샘플 비슷한 와인 데이터 */
const wines = ref([
  { id: 1, name: '와인A', type: '레드',      rating: 4.3, price: 32000, image: '' },
  { id: 2, name: '와인B', type: '화이트',    rating: 4.1, price: 28000, image: '' },
  { id: 3, name: '와인C', type: '스파클링',  rating: 4.7, price: 42000, image: '' },
  { id: 4, name: '와인D', type: '로제',      rating: 4.5, price: 36000, image: '' },
  { id: 5, name: '와인E', type: '주정강화',  rating: 4.5, price: 34000, image: '' },
])

/* 서버에서 rating이 나중에 들어올 것을 고려 */
const wine = reactive({
  name: 'Nyetimber, Classic Cuvee',
  rating: null,
  price: 32000,
  description:
    '이 와인은 라즈베리와 딸기 향이 더해져 매우 과일향이 풍부합니다. 입안에서는 붉은 베리의 아로마가 더욱 뚜렷하게 느껴지며, 상쾌한 산미와 잘 균형을 이루어 와인의 신선함을 돋보이게 합니다. 또한 탄탄한 구조감과 조화로운 마무리, 그리고 부드럽게 이어지는 여운이 특징입니다.',
  features: { 당도: 3, 산도: 4, 바디: 3, 탄닌: 2 },
  aromas: ['꽃향기', '열대과일 향', '시트러스', '스파이시함'],
  foodPairing: ['생선구이', '치킨', '피자', '파스타'],
})
wine.rating = 4.5

/* ===== 리뷰 정렬/리스트 ===== */
const sortBy = ref('latest')
const reviews = ref([
  { id: 1, author: '조창현', rating: 5, content: '진짜 최고의 맛!!', date: '2023-09-08' },
  { id: 2, author: '김가현', rating: 4, content: '산뜻하고 균형 좋아요', date: '2023-09-08' },
  { id: 3, author: '양창윤', rating: 4, content: '거부감 없이 맛있음', date: '2023-09-08' },
  { id: 4, author: '박나영', rating: 5, content: '너무 맛있어요', date: '2023-09-09' },
  { id: 5, author: '김민지', rating: 4, content: '정말정말 맛있어요', date: '2023-09-10' },
])

const visibleCount = ref(10)
function compareByDateDesc(a, b) {
  const ta = Date.parse(a?.date ?? '')
  const tb = Date.parse(b?.date ?? '')
  const byDate = (isNaN(tb) ? 0 : tb) - (isNaN(ta) ? 0 : ta)
  if (byDate !== 0) return byDate
  return (b.id ?? 0) - (a.id ?? 0)
}
function compareByRatingDesc(a, b) {
  const byRating = (b.rating ?? 0) - (a.rating ?? 0)
  if (byRating !== 0) return byRating
  return compareByDateDesc(a, b)
}
function compareByRatingAsc(a, b) {
  const byRating = (a.rating ?? 0) - (b.rating ?? 0)
  if (byRating !== 0) return byRating
  return compareByDateDesc(a, b)
}
const sortedReviews = computed(() => {
  const arr = reviews.value.slice()
  switch (sortBy.value) {
    case 'rating_desc': return arr.sort(compareByRatingDesc)
    case 'rating_asc':  return arr.sort(compareByRatingAsc)
    case 'latest':
    default:            return arr.sort(compareByDateDesc)
  }
})
const displayedReviews = computed(() => sortedReviews.value.slice(0, visibleCount.value))
function loadMore() {
  visibleCount.value += 10
  const need = visibleCount.value - reviews.value.length
  if (need > 0) {
    const list = []
    for (let j = 0; j < need; j++) {
      const id = reviews.value.length + list.length + 1
      list.push({
        id, author: `Guest${id}`,
        rating: Math.round((Math.random() * 4 + 1) * 2) / 2,
        content: '밸런스 좋네요!', date: new Date().toISOString().slice(0,10),
      })
    }
    reviews.value.push(...list)
  }
}

/* ===== 상단 별점 표시: 서버값 > 리뷰평균 > 없음 ===== */
const avgRatingFromReviews = computed(() => {
  if (!reviews.value.length) return null
  const sum = reviews.value.reduce((s, r) => s + Number(r.rating || 0), 0)
  return Math.round((sum / reviews.value.length) * 2) / 2
})
const displayScore = computed(() => {
  const v = Number(wine.rating)
  return Number.isFinite(v) ? Math.min(5, Math.max(0, v)) : avgRatingFromReviews.value
})
const hasScore = computed(() => displayScore.value != null)

/* ===== 스펙 카드 하단을 이미지 박스 하단에 수평 정렬 ===== */
function alignSpecsToImageBottom() {
  const img = imageBoxRef.value
  const specs = specsRef.value
  if (!img || !specs) return

  if (window.innerWidth <= 1024) {
    specs.style.marginTop = ''
    return
  }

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

/* ===== similar-wrap의 시작선을 image-box 왼쪽선에 정확히 맞추기 ===== */
function alignSimilarToImageLeft() {
  const img = imageBoxRef.value
  const outer = similarRef.value
  const inner = similarInnerRef.value
  if (!img || !outer || !inner) return

  if (window.innerWidth <= 1024) {
    inner.style.marginLeft = ''
    return
  }

  const imgLeft   = img.getBoundingClientRect().left + window.scrollX
  const outerLeft = outer.getBoundingClientRect().left + window.scrollX
  const delta = Math.max(0, Math.round(imgLeft - outerLeft))
  inner.style.marginLeft = `${delta}px`
}

/* ===== 레이아웃 안정 후 보정 ===== */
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

let ro // ResizeObserver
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

/* ===== 모달/별점 ===== */
const showModal = ref(false)
const rating = ref(0)
const hoverRating = ref(0)
const reviewText = ref('')
const errorMsg = ref('')
const displayRating = computed(() => hoverRating.value || rating.value)
const selectedRatingText = computed(() => `${(rating.value || 0).toFixed(1)} / 5`)
const MIN_LEN = 20
const MAX_LEN = 500
const canSubmit = computed(() =>
  rating.value > 0 && reviewText.value.length >= MIN_LEN && reviewText.value.length <= MAX_LEN
)
function fillPercent(i){ const val = displayRating.value - (i - 1); return (Math.max(0, Math.min(1, val)) * 100).toFixed(1) }
function starAria(i){ return `${i}번째 별` }
const HYST = 0.06
let lastHalf = 1.0, lastStarIdx = 0
function onHoverMove(e, i){
  const { left, width } = e.currentTarget.getBoundingClientRect()
  const x = e.clientX - left, frac = Math.max(0, Math.min(1, x / width))
  if (lastStarIdx !== i) { lastStarIdx = i; lastHalf = 1.0 }
  let half
  if (frac < 0.5 - HYST) half = 0.5
  else if (frac > 0.5 + HYST) half = 1.0
  else half = lastHalf
  lastHalf = half
  hoverRating.value = (i - 1) + half
}
function setRatingFromMouse(e, i){
  const { left, width } = e.currentTarget.getBoundingClientRect()
  const x = e.clientX - left, frac = Math.max(0, Math.min(1, x / width))
  rating.value = (i - 1) + (frac < 0.5 ? 0.5 : 1.0)
}
function setRatingFromTouch(e, i){
  const rect = e.currentTarget.getBoundingClientRect()
  const x = (e.touches?.[0]?.clientX ?? 0) - rect.left
  const frac = Math.max(0, Math.min(1, x / rect.width))
  rating.value = (i - 1) + (frac < 0.5 ? 0.5 : 1.0)
}

function openModal(){
  showModal.value = true
  setTimeout(() => { document.querySelector('.modal-card')?.focus() }, 0)
}
function closeModal(){
  showModal.value = false
  errorMsg.value = ''
}

/* 편집/삭제 */
const editingId = ref(null)
const editText = ref('')
const editError = ref('')
function startEdit(r){ editingId.value = r.id; editText.value = r.content; editError.value = '' }
function cancelEdit(){ editingId.value = null; editText.value = ''; editError.value = '' }
function saveEdit(id){
  if (editText.value.length < MIN_LEN) { editError.value = `리뷰는 최소 ${MIN_LEN}자 이상이어야 합니다.`; return }
  if (editText.value.length > MAX_LEN) { editError.value = `리뷰는 최대 ${MAX_LEN}자까지 가능합니다.`; return }
  const idx = reviews.value.findIndex(r => r.id === id)
  if (idx !== -1) reviews.value[idx] = { ...reviews.value[idx], content: editText.value }
  cancelEdit()
}
function deleteReview(id){
  if (editingId.value === id) cancelEdit()
  reviews.value = reviews.value.filter(r => r.id !== id)
  visibleCount.value = Math.min(visibleCount.value, reviews.value.length)
}

/* 제출 */
function submitReview(){
  if (!canSubmit.value) {
    if (rating.value === 0) errorMsg.value = '별점을 선택해주세요.'
    else if (reviewText.length < MIN_LEN) errorMsg.value = `리뷰는 최소 ${MIN_LEN}자 이상이어야 합니다.`
    else if (reviewText.length > MAX_LEN) errorMsg.value = `리뷰는 최대 ${MAX_LEN}자까지 가능합니다.`
    return
  }
  const id = reviews.value.length ? Math.max(...reviews.value.map(r => r.id)) + 1 : 1
  reviews.value.unshift({
    id,
    author: 'You',
    rating: Number(rating.value),
    content: reviewText.value,
    date: new Date().toISOString().slice(0, 10),
  })
  rating.value = 0
  hoverRating.value = 0
  reviewText.value = ''
  errorMsg.value = ''
  showModal.value = false
}

/* 스크롤 잠금/복원 */
const savedScrollY = ref(0)
watch(showModal, (val) => {
  if (typeof window === 'undefined') return
  if (val) {
    savedScrollY.value = window.scrollY || document.documentElement.scrollTop || 0
    document.body.style.position = 'fixed'
    document.body.style.top = `-${savedScrollY.value}px`
    document.body.style.left = '0'
    document.body.style.right = '0'
    document.body.style.width = '100%'
  } else {
    document.body.style.position = ''
    document.body.style.top = ''
    document.body.style.left = ''
    document.body.style.right = ''
    document.body.style.width = ''
    window.scrollTo(0, savedScrollY.value)
  }
})
</script>

<style scoped src="../styles/WineDetail.css"></style>
