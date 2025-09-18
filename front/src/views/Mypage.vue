<!-- src/views/Mypage.vue -->
<template>
  <div class="mypage page-lock">
    <!-- 좌측 사이드바 -->
    <aside class="sidebar">
      <img class="ivy" :src="ivyImg" alt="ivy" aria-hidden="true" />

      <div class="profile">
        <div class="avatar-wrap">
  <!-- 저장된 아바타(시드 기반) -->
          <Avatar
            v-if="avatarSeed"
            class="avatar"
            :size="170"
            :name="avatarSeed"
            :variant="avatarVariant"
            :colors="avatarColors"
            :square="false"
          />
          <!-- 없을 때만 플레이스홀더 -->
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
      <!-- 상단 인사 -->
      <section class="greeting">
        <img class="wine-set" :src="wineSetImg" alt="" aria-hidden="true" />
        <div class="hello-wrap">
          <p class="hello">반갑습니다,</p>
          <h1 class="username">김치찜맛 와인님!</h1>
        </div>
      </section>

      <!-- 내 관심 와인 -->
      <section class="panel">
        <header class="panel-head">
          <h3>내 관심 와인</h3>
          <button class="more" type="button" aria-label="내 관심 와인 더보기" @click="openWineModal">›</button>
        </header>

        <div class="cards">
          <WineCard
            v-for="w in wines.slice(0,4)"
            :key="w.id"
            v-bind="w"
            :clickable="true"
            :show-button="false"
          />
        </div>
      </section>

      <!-- 내가 작성한 리뷰 (모달 버튼만) -->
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
        <h3>내 관심 와인</h3>
        <div class="cards">
          <WineCard
            v-for="w in wines"
            :key="w.id"
            v-bind="w"
            :clickable="true"
            :show-button="false"
          />
        </div>
        <button class="close-btn" @click="closeWineModal">닫기</button>
      </div>

      <!-- 🔑 모달 바깥으로 튀어나오는 존햄 -->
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
        <h3>내가 작성한 리뷰</h3>
        <ul class="review-list">
          <li v-for="r in reviews" :key="r.id" class="review-item">
            <span class="review-title">{{ r.title }}</span>
            <span class="review-rate">★ {{ r.rate.toFixed(1) }}</span>
          </li>
        </ul>
        <button class="close-btn" @click="closeReviewModal">닫기</button>
      </div>

      <div class="hamster-bubble-review">
        <div class="bubble">당신이 경험한 와인들에 대한<br />생각들은 흥미롭군요.</div>
        <img class="hamster" :src="avatarSrc" alt="햄스터" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useAuthStore } from '@/stores/auth'
import WineCard from '@/components/WineCard.vue'
import Avatar from 'vue-boring-avatars'

import ivyImg     from '@/assets/Mypage/tree.png'
import wineSetImg from '@/assets/Mypage/wineset.png'

<<<<<<< HEAD
const auth = useAuthStore()

// 프로필(닉네임/이메일/아바타) - 셋업에서 saveProfile 한 값 사용
const nickname = computed(() =>
  auth.user?.nickname ||
  auth.user?.name ||
  auth.user?.email?.split('@')[0] ||
  'WindUp Guest'
)
const email = computed(() => auth.user?.email || 'guest@windup.app')

const avatarSeed    = computed(() => auth.user?.avatar || null)              // 시드 문자열
const avatarVariant = computed(() => auth.user?.avatarVariant || 'beam')     // 저장 안했으면 기본
const avatarColors  = computed(() => auth.user?.avatarColors || ["#92A1C6","#146A7C","#F0AB3D","#C271B4","#C20D90"])

// 나머지 기존 코드 그대로
const favoriteCount   = ref(28)
const reviewCount     = ref(12)
=======
import { onMounted, onUnmounted } from 'vue'

onMounted(() => {
  document.body.style.overflow = 'hidden'
})
onUnmounted(() => {
  document.body.style.overflow = ''
})

const avatarSrc = ref(avatarPng)
const favoriteCount = ref(28)
const reviewCount   = ref(12)
>>>>>>> f703441502fa49ba80b8aae8472617517d24e604
const isWineModalOpen = ref(false)
const isReviewModalOpen = ref(false)

const wines = ref([
  { id: 1, name: '와인3', type: '레드', rating: 4.3, price: 32000, image: '' },
  { id: 2, name: '와인3', type: '디저트', rating: 4.1, price: 32000, image: '' },
  { id: 3, name: '와인3', type: '스파클링', rating: 4.7, price: 32000, image: '' },
  { id: 4, name: '와인3', type: '스파클링', rating: 4.7, price: 32000, image: '' },
])
const reviews = ref([
  { id: 1, title: '가볍고 과실향 상큼! 입문자 추천', rate: 4.5 },
  { id: 2, title: '치즈랑 찰떡… 디저트와도 굿', rate: 4.2 },
])

function openReviewModal() { isReviewModalOpen.value = true }
function closeReviewModal() { isReviewModalOpen.value = false }
<<<<<<< HEAD
function openWineModal()   { isWineModalOpen.value = true }
function closeWineModal()  { isWineModalOpen.value = false }
=======

function openWineModal() { isWineModalOpen.value = true }
function closeWineModal() { isWineModalOpen.value = false }

>>>>>>> f703441502fa49ba80b8aae8472617517d24e604
</script>


<style scoped>
.mypage {
  display: grid;
  grid-template-columns: 320px 1fr;
  height: calc(100vh - 64px); /* 헤더 빼고 딱 맞게 */
  padding-top: 0;                        /* 패딩 절대 주면 안됨 */
  margin-top: 70px;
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
.avatar {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  display: block;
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
.hello { margin:0; font-size:25px; color:#3a2c28; font-weight:700; }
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
  margin: 10px; 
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
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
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
  padding: 20px;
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
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  padding: 10px;
  box-sizing: border-box;
}
.close-btn {
  margin-top: 12px;
  background: #8a6f5d;
  color: #fff;
  border: none;
  padding: 6px 12px;
  border-radius: 6px;
  cursor: pointer;
}
.review-list { list-style:none; margin:0; padding:2px 6px 0; display:grid; gap:10px; }
.review-item {
  display:flex; align-items:center; justify-content:space-between;
  background:#fffaf2; border:1px solid #f0e6dc;
  border-radius:10px; padding:10px 12px;
}
.review-title { font-size:14px; font-weight:600; }
.review-rate { font-size:13px; font-weight:700; color:#8a6f5d; }

/* ===== 존햄 모달 뿅 ===== */
.hamster-bubble {
  position: absolute;
  top: 18.5%;     /* 모달 위 살짝 */
  right: 12%;   /* 모달 오른쪽 살짝 */
  display: flex;
  align-items: flex-end;
  gap: 8px;
  z-index: 20;
}
.hamster-bubble .bubble {
  background: #fff;
  border-radius: 12px;
  padding: 8px 12px;
  box-shadow: 0 4px 8px rgba(0,0,0,0.15);
  font-size: 14px;
  line-height: 1.4;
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
.hamster-bubble-review .hamster {
  width: 50px;
  height: auto;
}
</style>
