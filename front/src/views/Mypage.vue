<!-- src/views/Mypage.vue -->
<template>
  <div class="mypage page-lock">
    <!-- 좌측 사이드바 -->
    <aside class="sidebar">
      <img class="ivy" :src="ivyImg" alt="ivy" aria-hidden="true" />

      <div class="profile">
        <div class="avatar-wrap">
          <Avatar
            v-if="avatarSeed"
            class="avatar"
            :size="170"
            :name="avatarSeed"
            :variant="avatarVariant"
            :colors="avatarColors"
            :square="false"
          />
          <div v-else class="avatar placeholder" aria-hidden="true"></div>
          <div class="avatar-ring"></div>
        </div>

        <h2 class="nickname">{{ nickname }}</h2>
        <p class="email">{{ email }}</p>

        <div class="stats">
          <div class="stat">
            <div class="num">{{ favoriteCount }}</div>
            <div class="label">관심 와인 수</div>
          </div>
          <div class="stat">
            <div class="num">{{ reviewCount }}</div>
            <div class="label">작성 리뷰 수</div>
          </div>
        </div>
      </div>
    </aside>

    <!-- 우측 메인 -->
    <main class="main">
      <section class="greeting">
        <img class="wine-set" :src="wineSetImg" alt="" aria-hidden="true" />
        <div class="hello-wrap">
          <p class="hello">반갑습니다,</p>
          <h1 class="username">{{ nickname }}님!</h1>
        </div>
      </section>

      <section class="panel">
        <header class="panel-head">
          <h3>내 관심 와인</h3>
          <button class="more" type="button" aria-label="내 관심 와인 더보기" @click="openWineModal">›</button>
        </header>

        <div class="cards">
          <WineCard
            v-for="w in wines.slice(0,5)"
            :key="w.id"
            :id="w.id"
            :name="w.name"
            :type="w.type"
            :rating="w.rating"
            :price="w.price"
            :img-url="w.imgUrl"
            :vintage="w.vintage"
            :country="w.country"
            :clickable="true"
            :show-button="false"
            :liked="true"
            @likeChanged="handleLikeChanged"
            @cardClick="goWineDetail" 
          />
        </div>
      </section>

      <section class="panel">
        <header class="panel-head">
          <h3>내가 작성한 리뷰</h3>
          <button class="more" type="button" aria-label="리뷰 모달 열기" @click="openReviewModal">›</button>
        </header>
      </section>
    </main>

    <!-- 관심 와인 모달 -->
    <div v-if="isWineModalOpen" class="modal-backdrop" @click.self="closeWineModal">
      <div class="modal">
        <div class="modal-head">
          <h3>내 관심 와인</h3>
          <button class="close-btn" @click="closeWineModal">×</button>
        </div>
        <div class="cards">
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
            :country="w.country"
            :clickable="true"
            :show-button="false"
            :liked="true"
            @likeChanged="handleLikeChanged"
            @cardClick="goWineDetail"
          />
        </div>
      </div>

      <div class="hamster-bubble">
        <div class="bubble">
          멋진 취향을 가지고 계시군요.<br />저 존햄도 반했어요.
        </div>
        <img class="hamster" :src="avatarSrc" alt="햄스터" />
      </div>
    </div>

    <!-- 리뷰 모달 -->
    <div v-if="isReviewModalOpen" class="modal-backdrop" @click.self="closeReviewModal">
      <div class="modal">
        <div class="modal-head">
          <h3>내가 작성한 리뷰</h3>
          <button class="close-btn" @click="closeReviewModal">×</button>
        </div>

        <ul class="review-list">
          <li v-for="r in reviews" :key="r.id" class="review-card">
            <template v-if="editingId !== r.id">
              <div class="review-header">
                <h4 class="wine-name">{{ r.wineName }}</h4>
                <div class="stars">
                  <i 
                    v-for="i in 5" 
                    :key="i" 
                    class="fa-star fa-solid"
                    :class="{ on: i <= r.rate }"
                  ></i>
                </div>
              </div>
              <p class="content">{{ r.title }}</p>
              <div class="review-footer">
                <span class="date">{{ r.date }}</span>
                <div class="review-actions">
                  <button class="edit" @click="startEdit(r)">수정</button>
                  <button class="danger" @click="deleteReview(r.id)">삭제</button>
                </div>
              </div>
            </template>
            <template v-else>
              <div class="review-top">
                <div class="stars editable">
                  <i
                    v-for="i in 5"
                    :key="i"
                    class="fa-star fa-solid"
                    :class="{ on: i <= (hoverRate || editRate) }"
                    @mouseenter="hoverStar(i)"
                    @mouseleave="hoverStar(0)"
                    @click="setStar(i)"
                  ></i>
                </div>
              </div>
              <textarea v-model="editText" class="review-edit-textarea"></textarea>
              <div class="edit-actions">
                <button class="btn save" @click="saveEdit(r.id)">저장</button>
                <button class="btn cancel" @click="cancelEdit">취소</button>
              </div>
            </template>
          </li>
        </ul>
      </div>
      <div class="hamster-bubble">
        <div class="bubble">
          당신이 경험한 와인들에 대한<br />생각은 흥미롭군요.
        </div>
        <img class="hamster" :src="avatarSrc" alt="햄스터" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import WineCard from '@/components/WineCard.vue'
import Avatar from 'vue-boring-avatars'
import ivyImg     from '@/assets/MyPage/tree.png'
import wineSetImg from '@/assets/MyPage/wineset.png'
import avatarPng  from '@/assets/MyPage/ham_modal.png'

onMounted(() => { document.body.style.overflow = 'hidden' })
onUnmounted(() => { document.body.style.overflow = '' })

const user = ref(null)
const loading = ref(true)
const errorMsg = ref(null)
const router = useRouter()

function goWineDetail(id) {
  router.push({ name: 'WineDetail', params: { id } })
}

/** ✅ 공통 API 호출 with refresh */
async function apiWithRefresh(requestFn) {
  try {
    return await requestFn()
  } catch (err) {
    if (err.response && err.response.status === 401) {
      try {
        const refreshToken = localStorage.getItem('refreshToken')
        if (!refreshToken) throw new Error('리프레시 토큰 없음')

        const refreshRes = await axios.post('/api/v1/auth/refresh', { refreshToken })
        if (refreshRes.data.isSuccess) {
          const newAccessToken = refreshRes.data.result.accessToken
          localStorage.setItem('accessToken', newAccessToken)

          // retry with new token
          return await requestFn(newAccessToken)
        }
      } catch (refreshErr) {
        console.error('🔴 토큰 갱신 실패:', refreshErr)
        errorMsg.value = '세션이 만료되었습니다. 다시 로그인해주세요.'
      }
    }
    throw err
  }
}

/** ✅ 내 정보 가져오기 */
async function fetchUser() {
  try {
    const token = localStorage.getItem('accessToken')
    if (!token) throw new Error('토큰 없음')

    const res = await axios.get('/api/v1/users/me', {
      headers: { Authorization: `Bearer ${token}` }
    })

    if (res.data.isSuccess) {
      user.value = res.data.result
    } else {
      errorMsg.value = res.data.message || '유저 정보를 불러올 수 없습니다.'
    }
  } catch (err) {
    // ✅ accessToken 만료 시 refreshToken으로 재발급
    if (err.response && err.response.status === 401) {
      try {
        const refreshToken = localStorage.getItem('refreshToken')
        if (!refreshToken) throw new Error('리프레시 토큰 없음')

        const refreshRes = await axios.post('/api/v1/auth/refresh', { refreshToken })
        if (refreshRes.data.isSuccess) {
          const newAccessToken = refreshRes.data.result.accessToken
          localStorage.setItem('accessToken', newAccessToken)

          // 다시 시도
          const retry = await axios.get('/api/v1/users/me', {
            headers: { Authorization: `Bearer ${newAccessToken}` }
          })
          if (retry.data.isSuccess) {
            user.value = retry.data.result
            return
          }
        } else {
          throw new Error('리프레시 실패')
        }
      } catch (refreshErr) {
        console.error("🔴 토큰 갱신 실패:", refreshErr)
        errorMsg.value = '세션이 만료되었습니다. 다시 로그인해주세요.'
        // 여기서 **바로 localStorage 지우지 말고**, 유저한테 알려주기만
        return
      }
    } else {
      errorMsg.value = '로그인을 먼저 해주세요'
    }
  } finally {
    loading.value = false
  }
}

/** ✅ 내가 작성한 리뷰 가져오기 */
/** ✅ 내가 작성한 리뷰 가져오기 */
async function fetchReviews() {
  await apiWithRefresh(async (newToken) => {
    const token = newToken || localStorage.getItem('accessToken')
    const res = await axios.get('/api/v1/users/me/reviews', {
      headers: { Authorization: `Bearer ${token}` }
    })
    if (res.data.isSuccess) {
      reviews.value = res.data.result.map(r => ({
        id: r.id,
        wineId: r.wineId,
        wineName: r.wineName,
        rate: r.rating ?? r.expertRating ?? 0,
        title: r.content,
        date: r.createdAt
      }))
    }
  })
}

/** ✅ 관심 와인 가져오기 */
async function fetchLikedWines() {
  await apiWithRefresh(async (newToken) => {
    const token = newToken || localStorage.getItem('accessToken')
    const res = await axios.get('/api/v1/users/me/wines/likes', {
      headers: { Authorization: `Bearer ${token}` }
    })

    if (res.data.isSuccess) {
      wines.value = (res.data.result || []).map(w => ({
        ...w,
        rating: w.rating ?? w.expertRating ?? 0
      }))
    }

    console.log("내 관심 와인 데이터:", wines.value)
  })
}

onMounted(fetchUser)
onMounted(fetchReviews)
onMounted(fetchLikedWines)

const nickname = computed(() =>
  user.value?.nickname ||
  user.value?.email?.split('@')[0] ||
  'WindUp Guest'
)
const email = computed(() => user.value?.email || 'guest@windup.app')

const avatarSeed    = computed(() => user.value?.uuid || null)
const avatarVariant = ref('beam')
const avatarColors  = ref(["#92A1C6","#146A7C","#F0AB3D","#C271B4","#C20D90"])
const avatarSrc     = ref(avatarPng)

const favoriteCount = computed(() => wines.value?.length ?? 0)
const reviewCount   = computed(() => user.value?.reviewCount ?? 0)
const wines = ref([])
const reviews = ref([])

/** 관심 와인 좋아요 변경 시 새로고침 */
function handleLikeChanged() {
  fetchLikedWines()
}

/** 모달 관련 상태 */
const isWineModalOpen = ref(false)
const isReviewModalOpen = ref(false)

const editingId = ref(null)
const editText = ref('')
const editRate = ref(0)
const hoverRate = ref(0)

function startEdit(r) {
  editingId.value = r.id
  editText.value = r.title
  editRate.value = r.rate
  hoverRate.value = 0
}
function cancelEdit() {
  editingId.value = null
  editText.value = ''
  editRate.value = 0
  hoverRate.value = 0
}
function hoverStar(i) { hoverRate.value = i }
function setStar(i) { editRate.value = i }
async function saveEdit(id) {
  const review = reviews.value.find(r => r.id === id)
  if (!review) return
  try {
    const token = localStorage.getItem('accessToken')
    if (!token) return

    const res = await axios.put(`/api/v1/wines/${review.wineId}/reviews/${id}`, {
      content: editText.value,
      rating: editRate.value
    }, {
      headers: { Authorization: `Bearer ${token}` }
    })

    if (res.data.isSuccess) {
      console.log("✅ 리뷰 수정 성공")
      await fetchReviews()   // 서버 데이터 다시 불러오기
      cancelEdit()
    } else {
      console.error("❌ 리뷰 수정 실패:", res.data.message)
    }
  } catch (err) {
    console.error("리뷰 수정 에러:", err)
  }
}

async function deleteReview(id) {
  const review = reviews.value.find(r => r.id === id)
  if (!review) return
  try {
    const token = localStorage.getItem('accessToken')
    if (!token) return

    const res = await axios.delete(`/api/v1/wines/${review.wineId}/reviews/${id}`, {
      headers: { Authorization: `Bearer ${token}` }
    })

    if (res.data.isSuccess) {
      console.log("🗑️ 리뷰 삭제 성공")
      await fetchReviews()
    } else {
      console.error("❌ 리뷰 삭제 실패:", res.data.message)
    }
  } catch (err) {
    console.error("리뷰 삭제 에러:", err)
  }
}

function openWineModal() { isWineModalOpen.value = true }
function closeWineModal() { isWineModalOpen.value = false }
function openReviewModal() { isReviewModalOpen.value = true }
function closeReviewModal() { isReviewModalOpen.value = false }
</script>

<style scoped>
.mypage {
  display: grid;
  grid-template-columns: 320px 1fr;
  height: calc(100vh - 64px); /* 헤더 빼고 딱 맞게 */
  padding-top: 0;
  margin-top: 70px;                        /* 패딩 절대 주면 안됨 */
  overflow: hidden;                      /* 내부 넘치는 거 잘라내기 */
  font-family: 'ONEMobileLight', sans-serif;
}
.hello, .username {
  font-family: 'Cafe24Classic', sans-serif;
}

/* ===== 좌측 사이드바 ===== */
.sidebar {
  background: #2f2420;
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 32px 16px;
  height: 100%;
  margin-left:60px;
  z-index: 2;
}
.ivy {
  position: absolute;
  top: 40px;
  left: -60px;
  width: 120px;
  opacity: .95;
  z-index: 2;
}
.profile {
  margin-top: 40px;
  text-align: center;
  color: #fff4eb;
  width: 100%;
  max-width: 230px;
  z-index: 3;
}

/* ===== 프로필 아바타 ===== */
.avatar-wrap {
  position: relative;
  width: 170px;
  height: 170px;
  margin: 6px auto 16px;
}

.avatar,
.avatar.placeholder {
  margin-top: 30px;
  width: 100%;
  height: 100%;
  border-radius: 50%;
  object-fit: cover;
  display: block;
  background: #d94b4b;
}
.avatar.placeholder { 
  background: linear-gradient(135deg,#d94b4b 0%,#e86565 100%); 
}


.nickname { font-size: 20px; font-weight: 800; margin: 40px 0 6px; }
.email    { font-size: 13px; color: #e8d8cc; margin-bottom: 18px; }

/* ===== 통계 ===== */
.stats { display: flex; flex-direction: column; gap: 12px; }
.stat {
  background: rgba(0, 0, 0, 0.25);
  border-radius: 12px;
  padding: 12px 8px;
}
.num { font-size: 20px; font-weight: 800; color: #fff; margin-bottom: 10px;}
.label { font-size: 13px; color: #e8d8cc; }

/* ===== 메인 ===== */
.main {
  position: relative;
  padding: 0px 20px 0px 0px;
  margin-top: 10px;
  overflow: hidden;
  z-index: 1;
}
.main::after {
  content:"";
  position:absolute;
  right:-120px; top:0;
  width:280px; height:100%;
  background: radial-gradient(closest-side, rgba(62,44,38,.25), rgba(62,44,38,0));
  pointer-events:none;
  z-index:-1;
}

/* ===== 인사말 ===== */
.greeting {
  display:flex;
  align-items:flex-end;
  justify-content:space-between;
  padding:0 6px;
  margin-bottom: 0px;
  margin-top: 10px;
}
.wine-set { height: 140px; object-fit: contain; opacity: .95; margin-left: 10px;}
.hello-wrap { text-align: right; margin-bottom: 15px;}
.hello { margin:0; font-size:20px; color:#3a2c28; font-weight:700; }
.username { margin:0; font-size:clamp(24px,3.6vw,40px); font-weight:900; color:#3a2c28; }

/* ===== 패널 ===== */
.panel {
  background:#fff;
  border-radius:14px;
  border:1px solid #f0e6dc;
  box-shadow:0 6px 18px rgba(34,22,17,.08);
  padding:14px 16px 12px;
  margin-top: 0;
  margin-bottom: 5px;
  width:100%;
  box-sizing: border-box;
}
.panel-head {
  display:flex; 
  align-items:center; 
  justify-content:space-between;
  margin-bottom:0px; 
  padding:0 6px;
}
.panel-head h3 { 
  margin:10px; 
  font-size:20px; 
  font-weight:800; 
  line-height: 1.2;
  display: flex;
  align-items: center;
}
.more { 
  border:0; 
  background:transparent; 
  font-size: 18px; 
  color:#8a6f5d; 
  cursor:pointer; 
}

/* ===== 와인 카드 ===== */
.cards {
  display:grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 6px;
  padding: 6px;
  box-sizing: border-box;
  overflow: hidden;
}

/* ===== 모달 ===== */
/* ===== 모달 (바텀시트) ===== */
.modal-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,.5);
  display:flex;
  justify-content:center;
  align-items:flex-end;   /* 바텀시트: 아래 고정 */
  z-index: 10;
}
.modal {
  background: #fff;
  border-radius: 14px 14px 0 0;   /* 위쪽만 둥글게 */
  padding: 0 20px 20px 20px;
  width: 100%;
  max-width: 1200px;
  height: 70vh;                   /* 바텀시트 높이 */
  overflow-y: auto;
  position: relative;
  z-index: 11;
  animation: slideUp 0.3s ease-out;
}
@keyframes slideUp {
  from { transform: translateY(100%); }
  to   { transform: translateY(0); }
}

.modal .cards {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 16px;
  padding: 10px;
  box-sizing: border-box;
}
.modal-head {
  position: sticky;
  width: 100%;
  top: 0;                  /* 상단 고정 */
  background: #fff;        /* 스크롤 내려도 뒷배경 안 비치게 */
  z-index: 20;             /* 카드보다 위에 올라오게 */
  color:#3a2c28;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 12px 0px 12px;
  border-bottom: 1px solid #dccbbf7a;
}

.close-btn {
  background: transparent;
  border: none;
  font-size: 22px;
  font-weight: bold;
  color: #333;
  cursor: pointer;
}
.close-btn:hover {
  color: #8a6f5d;
}

.modal, 
.modal button, 
.modal textarea {
  font-family: 'ONEMobileLight', sans-serif;
}

/* ===== 리뷰 카드 ===== */
.review-card {
  background: #ffffff;
  border-radius: 10px;
  padding: 12px 25px;
  margin-bottom: 16px;
  box-shadow: 0 2px 6px rgba(0,0,0,0.05);
  border: 1px solid #dccbbf7a;
}

/* 리뷰 상단 */
/* 상단: 와인 이름 + 별점 */
.review-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 0px;
  margin-bottom: 10px;
}
.wine-name {
  font-size: 20px;
  font-weight: 700;
  color: #3a2c28;
  margin: 0;
}

/* 하단: 날짜 + 버튼 */
.review-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 13px;
}
.review-footer .date {
  font-size: 12px;
  color: #999;
}
.review-footer .review-actions {
  display: flex;
  gap: 6px;
}
.review-footer .review-actions button {
  background: none;
  border: none;
  font-size: 12px;
  color: #5a463a;
  cursor: pointer;
  padding: 0;
}

.review-footer .review-actions button:hover {
  color: inherit; /* 기본색 유지 */
}

/* 수정 버튼만 따로 */
.review-footer .review-actions button.edit:hover {
  color: #8a6f5d; /* 갈색 톤 (예시) */
}

/* 삭제 버튼은 여전히 빨간색 */
.review-footer .review-actions .danger:hover {
  color: #c83232;
}


/* 별점 공통 */
.stars {
  display: flex;
  gap: 4px;
  font-size: 20px;
}

.fa-star {
  color: #ccc;
  transition: transform 0.2s ease, color 0.2s ease;
}

.fa-star.on {
  color: #f5a623; /* 기본 별 색 */
}

.fa-star:hover {
  color: #ffb84d; /* 호버 시 색상 */
}

/* 조회 모드: 그냥 보여주기만 */
.stars .fa-star {
  color: #ccc;
  cursor: default;
  pointer-events: none;   /* 마우스 이벤트 막기 */
}
.stars .fa-star.on {
  color: #f5a623;
}

/* 수정 모드: 인터랙션 허용 */
.stars.editable .fa-star {
  cursor: pointer;
  pointer-events: auto;
  transition: transform 0.2s ease, color 0.2s ease;
}
.stars.editable .fa-star:hover {
  transform: scale(1.2);
  color: #ffb84d;
}


/* 리뷰 본문 */
.review-card .content {
  font-size: 17px;
  color: #3a2c28;
  margin: 0 0 6px;
}
.review-card .date {
  font-size: 12px;
  color: #999;
}

/* 리스트 점 제거 */
.review-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

/* textarea 개선 */
.review-edit-textarea {
  margin-top: 12px;
  background: #8a6f5d;
  color: #fff;
  border: none;
  font-size: 22px;
  font-weight: bold;
  color: #333;
  cursor: pointer;
}
.close-btn:hover {
  color: #8a6f5d;
}

.modal, 
.modal button, 
.modal textarea {
  font-family: 'ONEMobileLight', sans-serif;
}

/* ===== 리뷰 카드 ===== */
.review-card {
  background: #ffffff;
  border-radius: 10px;
  padding: 12px 25px;
  margin-bottom: 16px;
  box-shadow: 0 2px 6px rgba(0,0,0,0.05);
  border: 1px solid #dccbbf7a;
}

/* 리뷰 상단 */
/* 상단: 와인 이름 + 별점 */
.review-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 0px;
  margin-bottom: 10px;
}
.wine-name {
  font-size: 20px;
  font-weight: 700;
  color: #3a2c28;
  margin: 0;
}

/* 하단: 날짜 + 버튼 */
.review-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 13px;
}
.review-footer .date {
  font-size: 12px;
  color: #999;
}
.review-footer .review-actions {
  display: flex;
  gap: 6px;
}
.review-footer .review-actions button {
  background: none;
  border: none;
  font-size: 12px;
  color: #5a463a;
  cursor: pointer;
  padding: 0;
}

.review-footer .review-actions button:hover {
  color: inherit; /* 기본색 유지 */
}

/* 수정 버튼만 따로 */
.review-footer .review-actions button.edit:hover {
  color: #8a6f5d; /* 갈색 톤 (예시) */
}

/* 삭제 버튼은 여전히 빨간색 */
.review-footer .review-actions .danger:hover {
  color: #c83232;
}


/* 별점 공통 */
.stars {
  display: flex;
  gap: 4px;
  font-size: 20px;
}

.fa-star {
  color: #ccc;
  transition: transform 0.2s ease, color 0.2s ease;
}

.fa-star.on {
  color: #f5a623; /* 기본 별 색 */
}

.fa-star:hover {
  color: #ffb84d; /* 호버 시 색상 */
}

/* 조회 모드: 그냥 보여주기만 */
.stars .fa-star {
  color: #ccc;
  cursor: default;
  pointer-events: none;   /* 마우스 이벤트 막기 */
}
.stars .fa-star.on {
  color: #f5a623;
}

/* 수정 모드: 인터랙션 허용 */
.stars.editable .fa-star {
  cursor: pointer;
  pointer-events: auto;
  transition: transform 0.2s ease, color 0.2s ease;
}
.stars.editable .fa-star:hover {
  transform: scale(1.2);
  color: #ffb84d;
}


/* 리뷰 본문 */
.review-card .content {
  font-size: 17px;
  color: #3a2c28;
  margin: 0 0 6px;
}
.review-card .date {
  font-size: 12px;
  color: #999;
}

/* 리스트 점 제거 */
.review-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

/* textarea 개선 */
.review-edit-textarea {
  margin-top: 12px;
  width: 100%;
  min-height: 80px;
  padding: 10px 12px;
  border: 1.5px solid #e0d4c7;
  border-radius: 10px;
  font-size: 14px;
  resize: vertical;
  background: #fffdfa;
  transition: border-color 0.2s, box-shadow 0.2s;
  box-sizing: border-box;
}
.review-edit-textarea:focus {
  outline: none;
  border-color: #b5a3a3;
  box-shadow: 0 0 0 2px rgba(228, 228, 228, 0.2);
}

/* 버튼 디자인 */
.edit-actions {
  margin-top: 10px;
  display: flex;
  gap: 10px;
  justify-content: flex-end;
}
.edit-actions .btn {
  width: 70px;
  padding: 8px 0;
  font-size: 14px;
  /* font-weight: 600; */
  border-radius: 8px;
  cursor: pointer;
  transition: background 0.2s, transform 0.1s;
  border: none;
  text-align: center;
}
.edit-actions .btn.save {
  background: #615555;
  color: #fff;
}
.edit-actions .btn.save:hover {
  background: #b93d3d;
}
.edit-actions .btn.cancel {
  background: #f0e6dc;
  color: #3a2c28;
}
.edit-actions .btn.cancel:hover {
  background: #e4d8ce;
}

.review-actions button {
  background: none;       /* 배경 제거 */
  border: none;           /* 테두리 제거 */
  color: #5a463a;         /* 기본 텍스트 색 */
  font-size: 14px;
  cursor: pointer;
  padding: 0;
  margin-left: 8px;
  transition: color 0.2s ease;
}

.review-actions button:hover {
  color: #d94b4b;         /* 호버 시 포인트 컬러 */
}

.review-actions .danger {
  color: #b33a3a;         /* 삭제 버튼은 조금 더 강한 색 */
}

.review-actions .danger:hover {
  color: #ff4d4d;
}

/* ===== 존햄 모달 뿅 ===== */
.hamster-bubble {
  position: absolute;
  top: 17.2%;     /* 모달 위 살짝 */
  right: 12%;   /* 모달 오른쪽 살짝 */
  display: flex;
  align-items: flex-end;
  /* gap: 2px; */
  z-index: 20;
}
.hamster-bubble .bubble {
  background: #ffeb9b;
  border-radius: 12px;
  padding: 16px 24px;
  box-shadow: 0 4px 8px rgba(0,0,0,0.15);
  font-size: 14px;
  line-height: 1.4;
  margin-bottom: 10px;
  color:#3a2c28;
  text-align: center;
}

.hamster-bubble .hamster {
  width: 50px;
  height: auto;
}

.hamster-bubble-review {
  position: absolute;
  top: 18.5%;     /* 모달 위 살짝 */
  right: 12%;   /* 모달 오른쪽 살짝 */
  display: flex;
  align-items: flex-end;
  gap: 8px;
  z-index: 20;
}
.hamster-bubble-review .bubble {
  background: #fff;
  border-radius: 12px;
  padding: 8px 12px;
  box-shadow: 0 4px 8px rgba(0,0,0,0.15);
  font-size: 14px;
  line-height: 1.4;
}
:deep(.hamster-bubble .hamster) {
  width: 100px;
  height: auto;
}
</style>
