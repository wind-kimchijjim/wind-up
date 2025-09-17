<template>
  <div class="login-page" :style="loginBgStyle">
    <div class="card">
      <!-- 로고 -->
      <img :src="logoImg" alt="WindUp" class="logo-img" />
      <!-- 햄 마스코트 -->
      <img :src="hamImg" alt="" aria-hidden="true" class="ham-mascot" />

      <!-- 문구 -->
      <p class="headline">저 존 햄과 와인 탐험을 시작해봐요</p>
      <p class="caption">구글 계정으로 가입할 수 있습니다.</p>

      <!-- Google 로그인 (clientId 있을 때만 노출) -->
      <div v-if="hasRealClientId" class="gis-wrap">
        <!-- 전역 함수명(googleCallback) 사용 -->
        <div
          id="g_id_onload"
          :data-client_id="clientId"
          data-auto_prompt="false"
          data-callback="googleCallback"
        ></div>

        <div
          class="g_id_signin"
          data-type="standard"
          data-size="large"
          data-shape="pill"
          data-text="continue_with"
          data-logo_alignment="left"
        ></div>

        <div class="or">또는</div>
      </div>

      <!-- 개발용 게스트 -->
      <button class="guest-btn" @click="devStart">개발용 게스트로 시작하기</button>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

import bgImg   from '@/assets/SignUp_Login/background.jpg'
import logoImg from '@/assets/SignUp_Login/wind_up.png'
import hamImg  from '@/assets/SignUp_Login/ham2.png'

const rawClientId = import.meta.env.VITE_GOOGLE_CLIENT_ID
const hasRealClientId = !!rawClientId && rawClientId !== 'DUMMY_CLIENT_ID'
const clientId = hasRealClientId ? rawClientId : undefined

const loginBgStyle = computed(() => ({
  backgroundImage: `linear-gradient(rgba(0,0,0,.35), rgba(0,0,0,.35)), url(${bgImg})`,
  backgroundPosition: 'center',
  backgroundSize: 'cover',
  backgroundRepeat: 'no-repeat'
}))

const router = useRouter()
const auth = useAuthStore()

// Google GIS는 data-callback에 '전역 함수명'을 기대 → onMounted에서 window에 등록
function googleCallbackImpl(res) {
  try {
    const idToken = res?.credential
    if (!idToken) throw new Error('No credential')
    auth.loginWithGoogleIdToken(idToken)
    goNext()
  } catch (e) {
    console.error(e)
    alert('구글 로그인 처리 실패')
  }
}
onMounted(() => {
  window.googleCallback = googleCallbackImpl
})

function devStart() {
  auth.devLogin()
  goNext()
}
function goNext() {
  if (auth.profileCompleted) router.push('/')
  else router.push('/profile-setup')
}
</script>

<style scoped>
/* ====== 폰트: Cafe24Classictype (이 페이지에서만 사용) ====== */
@font-face {
  font-family: 'Cafe24ClassicType';
  src:
    url('../assets/fonts/Cafe24Classictype-v1.1.woff2') format('woff2'),
    url('../assets/fonts/Cafe24Classictype-v1.1.woff')  format('woff');
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}

.login-page {
  font-family: 'Cafe24ClassicType', 'Noto Sans KR', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
  min-height: 100vh;
  display: grid;
  place-items: center;
}

.card {
  position: relative;         /* 햄 위치 기준점 */
  overflow: visible;          /* 튀어나와도 보이게 */
  width: min(560px, 92vw);
  background: rgba(0, 0, 0, 0.65);
  color: #fff;
  border-radius: 20px;
  padding: 32px 36px;
  text-align: center;
  box-shadow: 0 12px 40px rgba(0,0,0,.35);
}

.logo-img { width: 160px; height: auto; display: block; margin: 6px auto 12px; }
.headline { font-size: 18px; margin: 6px 0 4px; }
.caption  { font-size: 13px; opacity: .9; margin-bottom: 16px; }

.gis-wrap { margin-top: 6px; }
.or { margin: 14px 0; font-size: 13px; color: #ddd; opacity: .9; }

/* 버튼 폰트가 리셋에 의해 바뀌는 것 방지 */
.guest-btn { font: inherit; }  /* 먼저 상속으로 초기화 */
.guest-btn,
.guest-btn * {
  font-family: 'Cafe24ClassicType', 'Noto Sans KR', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif !important;
  font-weight: 400;
}

.guest-btn {
  width: 100%;
  padding: 12px 16px;
  border-radius: 12px;
  border: 1px solid rgba(255,255,255,.35);
  background: transparent;
  color: #fff;
  cursor: pointer;
}
.guest-btn:hover { background: rgba(255,255,255,.08); }

/* 햄 마스코트: 카드 오른쪽 위 모서리에서 살짝 튀어나오게 + 반응형 */
.ham-mascot{
  position: absolute;
  top: -56px;
  right: -10px;
  width: 150px;
  height: auto;
  pointer-events: none;
  user-select: none;
  filter: drop-shadow(0 8px 14px rgba(0,0,0,.35));
  z-index: 2;
}


@media (max-width: 1024px){ .ham-mascot{ top:-44px; right:-8px;  width:140px; } }
@media (max-width: 768px) { .ham-mascot{ top:-36px; right:-6px;  width:124px; } }
@media (max-width: 480px) { .ham-mascot{ top:-28px; right:-4px;  width:110px; } }
</style>
