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

      <!-- 2) 오른쪽: 본문+스펙 -->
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
        <p class="desc">{{ wine.description }}</p>

        <!-- 특징 (가로 한줄) -->
        <div class="features-row">
          <div v-for="(val, key) in wine.features" :key="key" class="feature">
            <span class="label">{{ key }}</span>
            <div class="dots">
              <span v-for="i in 5" :key="i" :class="['dot', { active: i <= val }]"></span>
            </div>
          </div>
        </div>

        <!-- 아로마 & 음식매칭 + 스펙 -->
        <div class="tags-spec-grid">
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
          <button class="btn" @click="openModal">Write a Review</button>
        </div>
      </div>

      <ul class="review-list">
        <li v-for="r in displayedReviews" :key="r.id" class="review-card">
          <div class="review-top">
            <div class="stars">
              <span v-for="i in 5" :key="i" :class="['star', { on: i <= Math.round(r.rating) }]">★</span>
            </div>
            <span class="name">{{ r.author }}</span>

            <!-- 액션 버튼 (우측) -->
            <div class="review-actions">
              <button class="icon-btn" @click="startEdit(r)">수정</button>
              <button class="icon-btn danger" @click="deleteReview(r.id)">삭제</button>
            </div>
          </div>

          <!-- 보기 상태 -->
          <template v-if="editingId !== r.id">
            <p class="content">{{ r.content }}</p>
            <span class="date">{{ r.date }}</span>
          </template>

          <!-- 편집 상태 -->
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
              <button class="btn" @click="saveEdit(r.id)">저장</button>
              <button class="btn ghost" @click="cancelEdit">취소</button>
            </div>
          </template>
        </li>
      </ul>

      <div class="reviews-footer">
        <button class="btn ghost" @click="loadMore()">Load More Reviews</button>
      </div>
    </section>

    <!-- ===== 리뷰 작성 모달 (0.5 단위 + 깜빡임 최소화) ===== -->
    <div
      v-if="showModal"
      class="modal-overlay"
      role="dialog"
      aria-modal="true"
      aria-labelledby="reviewModalTitle"
      @click.self="closeModal"
    >
      <div class="modal-card" @keydown.esc="closeModal" tabindex="0">
        <div class="modal-header">
          <h3 id="reviewModalTitle">Write a Review</h3>
          <button class="modal-close" @click="closeModal" aria-label="close">✕</button>
        </div>

        <div class="modal-body">
          <!-- 별점 -->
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
              >
                <span class="star-stack">
                  <span class="star-base">★</span>
                  <span class="star-fill" :style="{ width: fillPercent(i) + '%' }">★</span>
                </span>
              </button>

              <!-- ⭐ 고정 표기 (선택된 rating만) -->
              <span class="rating-text">
                {{ selectedRatingText }}
              </span>
            </div>
          </div>

          <!-- 리뷰 입력 -->
          <label class="textarea-label" for="reviewText">리뷰</label>
          <textarea
            id="reviewText"
            class="review-textarea"
            v-model.trim="reviewText"
            :maxlength="MAX_LEN"
            rows="5"
            placeholder="리뷰를 입력해주세요."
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
          <button class="btn ghost" @click="closeModal">취소</button>
          <button class="btn" :disabled="!canSubmit" @click="submitReview">등록</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import wineImage from '@/assets/chat_bot/sample.png'

const wine = {
  name: 'Nyetimber, Classic Cuvee',
  price: 32000,
  description:
    'It is a very fruity wine enhanced by notes of raspberries and strawberries. On the palate the red berries aroma is also evident, well balanced with a nice acidity which characterizes this wine with a great freshness, a solid structure and a harmonious final with a soft persistence.',
  features: { 당도: 3, 산도: 4, 바디: 3, 탄닌: 2 },
  aromas: ['꽃향기', '열대과일 향', '시트러스', '스파이시함'],
  foodPairing: ['생선구이', '치킨', '피자', '파스타'],
}

import { ref, computed, watch } from 'vue'

/* ===== 리뷰 리스트/정렬 ===== */
const sortBy = ref('latest')
const reviews = ref([
  { id: 1, author: '조창현', rating: 5, content: '진짜 최고의 맛!!', date: '2023-09-08' },
  { id: 2, author: '김가현', rating: 4, content: '산뜻하고 균형 좋아요', date: '2023-09-08' },
  { id: 3, author: '양창윤', rating: 4, content: '거부감 없이 맛있음', date: '2023-09-08' },
  { id: 4, author: '박나영', rating: 5, content: '너무 맛있어요', date: '2023-09-08' },
  { id: 5, author: '김민지', rating: 4, content: '정말정말 맛있어요', date: '2023-09-08' },
])
/* 처음엔 10개만 표시; 더보기로 10개씩 증가 */
const visibleCount = ref(10)
// 정렬 함수
function compareByDateDesc(a, b) {
  // 날짜가 ISO형식(YYYY-MM-DD)이므로 Date 파싱 안정적
  const ta = new Date(a.date).getTime()
  const tb = new Date(b.date).getTime()
  if (!isNaN(ta) && !isNaN(tb)) return tb - ta
  // 날짜가 없으면 id 기준으로 대체 (id 큰 게 최신이라 가정)
  return (b.id ?? 0) - (a.id ?? 0)
}
const sortedReviews = computed(() => {
  const arr = [...reviews.value]

  switch (sortBy.value) {
    case 'rating_desc':
      return arr.sort((a, b) => {
        if (b.rating !== a.rating) return b.rating - a.rating
        return compareByDateDesc(a, b) // 동점이면 최신 우선
      })
    case 'rating_asc':
      return arr.sort((a, b) => {
        if (a.rating !== b.rating) return a.rating - b.rating
        return compareByDateDesc(a, b) // 동점이면 최신 우선
      })
    case 'latest':
    default:
      return arr.sort(compareByDateDesc)
  }
})
/* 화면에 보여줄 리스트 */
const displayedReviews = computed(() => sortedReviews.value.slice(0, visibleCount.value))

/* 10개씩 더 보기: 부족하면 더미로 채움 */
function loadMore() {
  // 10개 더 노출
  visibleCount.value += 10

  // 데이터가 부족하면 더미 데이터를 생성해서 추가
  const need = visibleCount.value - reviews.value.length
  if (need > 0) {
    const list = []
    for (let j = 0; j < need; j++) {
      const id = reviews.value.length + list.length + 1
      list.push({
        id,
        author: `Guest${id}`,
        rating: Math.round((Math.random() * 4 + 1) * 2) / 2, // 0.5 단위 랜덤 1.0~5.0
        content: '밸런스 좋네요!',
        date: new Date().toISOString().slice(0, 10),
      })
    }
    reviews.value.push(...list)
  }
}

/* ===== 리뷰 수정/삭제 ===== */
const editingId = ref(null)
const editText = ref('')
const editError = ref('')

function startEdit(r) {
  editingId.value = r.id
  editText.value = r.content
  editError.value = ''
}
function cancelEdit() {
  editingId.value = null
  editText.value = ''
  editError.value = ''
}
const MIN_LEN = 20
const MAX_LEN = 500
function saveEdit(id) {
  if (editText.value.length < MIN_LEN) {
    editError.value = `리뷰는 최소 ${MIN_LEN}자 이상이어야 합니다.`
    return
  }
  if (editText.value.length > MAX_LEN) {
    editError.value = `리뷰는 최대 ${MAX_LEN}자까지 가능합니다.`
    return
  }
  const idx = reviews.value.findIndex((r) => r.id === id)
  if (idx !== -1) {
    reviews.value[idx] = { ...reviews.value[idx], content: editText.value }
  }
  cancelEdit()
}
function deleteReview(id) {
  reviews.value = reviews.value.filter((r) => r.id !== id)
}

/* ===== 모달/폼 상태 ===== */
const showModal = ref(false)
const rating = ref(0)        // 0.0 ~ 5.0, 0.5 단위 (선택된 값)
const hoverRating = ref(0)   // 호버 시 임시 표시 (별 채움만 영향)
const reviewText = ref('')
const errorMsg = ref('')

/* 별 채움은 hover 우선, 숫자 표기는 선택값만 */
const displayRating = computed(() => hoverRating.value || rating.value)
const selectedRatingText = computed(() => `${(rating.value || 0).toFixed(1)} / 5`)

const canSubmit = computed(() =>
  rating.value > 0 && reviewText.value.length >= MIN_LEN && reviewText.value.length <= MAX_LEN
)

/* 채움 퍼센트: i번째 별(1~5)에 대해 0~100% */
function fillPercent(i) {
  const val = displayRating.value - (i - 1)
  const pct = Math.max(0, Math.min(1, val)) * 100
  return pct.toFixed(1)
}
/* 접근성 라벨 */
function starAria(i) {
  return `${i}번째 별`
}

/* ========= 흔들림 완화: 히스테리시스 적용 ========= */
const HYST = 0.06 // 6% 완충 구간
let lastHalf = 1.0
let lastStarIdx = 0

function onHoverMove(e, i) {
  const { left, width } = e.currentTarget.getBoundingClientRect()
  const x = e.clientX - left
  const frac = Math.max(0, Math.min(1, x / width))

  if (lastStarIdx !== i) { lastStarIdx = i; lastHalf = 1.0 }

  let half
  if (frac < 0.5 - HYST) half = 0.5
  else if (frac > 0.5 + HYST) half = 1.0
  else half = lastHalf

  lastHalf = half
  hoverRating.value = (i - 1) + half
}

function setRatingFromMouse(e, i) {
  const { left, width } = e.currentTarget.getBoundingClientRect()
  const x = e.clientX - left
  const frac = Math.max(0, Math.min(1, x / width))
  const half = frac < 0.5 ? 0.5 : 1.0
  rating.value = (i - 1) + half
}

function openModal() {
  showModal.value = true
  setTimeout(() => {
    const el = document.querySelector('.modal-card')
    el && el.focus()
  }, 0)
}
function closeModal() {
  showModal.value = false
  errorMsg.value = ''
}
function submitReview() {
  if (!canSubmit.value) {
    if (rating.value === 0) errorMsg.value = '별점을 선택해주세요.'
    else if (reviewText.value.length < MIN_LEN) errorMsg.value = `리뷰는 최소 ${MIN_LEN}자 이상이어야 합니다.`
    else if (reviewText.value.length > MAX_LEN) errorMsg.value = `리뷰는 최대 ${MAX_LEN}자까지 가능합니다.`
    return
  }
  const id = reviews.value.length + 1
  reviews.value.unshift({
    id,
    author: 'You',
    rating: rating.value,
    content: reviewText.value,
    date: new Date().toISOString().slice(0, 10),
  })
  rating.value = 0
  hoverRating.value = 0
  reviewText.value = ''
  errorMsg.value = ''
  showModal.value = false
}

/* 모달 열릴 때 body 스크롤 잠금 */
watch(showModal, (val) => {
  if (typeof document === 'undefined') return
  document.body.style.overflow = val ? 'hidden' : ''
})
</script>
<style scoped src="../styles/WineDetail.css"></style>