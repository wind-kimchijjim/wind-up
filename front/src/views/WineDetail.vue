<template>
  <div class="wine-page">
    <!-- ===== 상단 2열: 이미지 / 본문+스펙 ===== -->
    <section class="top-grid">
      <!-- 1) 왼쪽: 와인 이미지 -->
      <div class="col image-col">
        <div class="image-box">
          <img :src="wineImage" alt="wine bottle" />
        </div>
      </div>

      <!-- 2) 오른쪽: 본문 + 스펙 -->
      <div class="col content-col">
        <div class="breadcrumbs">
          <span class="pill">화이트</span>
          <span>🇫🇷 프랑스 (France)</span>
        </div>

        <h1 class="title">{{ wine.name }}</h1>

        <div class="rating-row">
          <span class="stars">★★★★☆</span>
          <span class="score">4.5/5</span>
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

          <!-- 왼쪽 컬럼: 아로마/음식/비슷한 와인 -->
          <div class="left-col">
            <div class="tags-blocks">
              <div class="tag-block">
                <h4>아로마</h4>
                <ul class="chip-list">
                  <li v-for="(a, i) in wine.aromas" :key="i" class="chip">{{ a }}</li>
                </ul>
              </div>

              <div class="tag-block">
                <h4>음식매칭</h4>
                <ul class="chip-list">
                  <li v-for="(f, i) in wine.foodPairing" :key="i" class="chip">{{ f }}</li>
                </ul>
              </div>
            </div>

            <h4 class="similar-title">이 와인과 비슷한 와인</h4>
            <div class="cards detail-cards">
              <WineCard
                v-for="w in wines.slice(0, 4)"
                :key="w.id"
                v-bind="w"
                :clickable="true"
                :show-button="false"
              />
            </div>
          </div>

          <!-- 오른쪽 컬럼: 스펙 카드 -->
          <aside class="specs-card">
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
        <!-- ★ FIX: form으로 감싸고 @submit.prevent 로 확실히 전송 -->
        <form class="modal-card" @submit.prevent="submitReview" @keydown.esc="closeModal" tabindex="0">
          <div class="modal-header">
            <h3 id="reviewModalTitle">Write a Review</h3>
            <button class="modal-close" type="button" @click="closeModal" aria-label="close">✕</button>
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
            <!-- ★ FIX: type=submit + 힌트 -->
            <button
              class="btn"
              type="submit"
              :disabled="!canSubmit"
              :title="!canSubmit ? '별점 + 최소 20자 리뷰가 필요해요' : ''"
            >
              등록
            </button>
          </div>
        </form>
      </div>
    </teleport>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import wineImage from '@/assets/chat_bot/sample.png'
import WineCard from '@/components/WineCard.vue'

/* 샘플 비슷한 와인 데이터 */
const wines = ref([
  { id: 1, name: '와인A', type: '레드', rating: 4.3, price: 32000, image: '' },
  { id: 2, name: '와인B', type: '화이트', rating: 4.1, price: 28000, image: '' },
  { id: 3, name: '와인C', type: '스파클링', rating: 4.7, price: 42000, image: '' },
  { id: 4, name: '와인D', type: '로제', rating: 4.5, price: 36000, image: '' },
])

const wine = {
  name: 'Nyetimber, Classic Cuvee',
  price: 32000,
  description:
    'It is a very fruity wine enhanced by notes of raspberries and strawberries. On the palate the red berries aroma is also evident, well balanced with a nice acidity which characterizes this wine with a great freshness, a solid structure and a harmonious final with a soft persistence.',
  features: { 당도: 3, 산도: 4, 바디: 3, 탄닌: 2 },
  aromas: ['꽃향기', '열대과일 향', '시트러스', '스파이시함'],
  foodPairing: ['생선구이', '치킨', '피자', '파스타'],
}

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

/* 편집/삭제 */
const editingId = ref(null)
const editText = ref('')
const editError = ref('')
const MIN_LEN = 20
const MAX_LEN = 500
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

/* ===== 모달/별점 ===== */
const showModal = ref(false)
const rating = ref(0)
const hoverRating = ref(0)
const reviewText = ref('')
const errorMsg = ref('')
const displayRating = computed(() => hoverRating.value || rating.value)
const selectedRatingText = computed(() => `${(rating.value || 0).toFixed(1)} / 5`)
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
/* ★ 모바일 터치 지원 */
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

/* 제출 */
function submitReview(){
  if (!canSubmit.value) {
    if (rating.value === 0) errorMsg.value = '별점을 선택해주세요.'
    else if (reviewText.value.length < MIN_LEN) errorMsg.value = `리뷰는 최소 ${MIN_LEN}자 이상이어야 합니다.`
    else if (reviewText.value.length > MAX_LEN) errorMsg.value = `리뷰는 최대 ${MAX_LEN}자까지 가능합니다.`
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
  // 초기화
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
