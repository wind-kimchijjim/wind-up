<template>
  <div class="login-page" :style="loginBgStyle">
    <div class="card">
      <img :src="logoImg" alt="WindUp" class="logo-img" />
      <img :src="hamImg" alt="" aria-hidden="true" class="ham-mascot" />

      <p class="headline">저 존 햄과 와인 탐험을 시작해봐요</p>
      <p class="caption">구글 계정으로 가입할 수 있습니다.</p>

      <button class="google-btn" @click="goGoogle">Google로 시작하기</button>

      <p v-if="!API_BASE" class="warn">
        ※ .env의 VITE_API_BASE가 설정되지 않아 기본값(로컬 8080)을 사용합니다.
      </p>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import bgImg   from '@/assets/SignUp_Login/background.jpg'
import logoImg from '@/assets/SignUp_Login/wind_up.png'
import hamImg  from '@/assets/SignUp_Login/ham2.png'

/**
 * REST API 베이스 (예: /api/v1)
 * - 이건 일반 API 호출용으로만 사용
 */
const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8080/api/v1'

/**
 * ✅ OAuth는 반드시 "서버 루트"로 호출
 * - 개발:  http://localhost:8080
 * - 배포:  https://j13e201.p.ssafy.io
 * - Vite 프록시를 쓴다면 상대경로('/oauth2/...')만 써도 됨
 */
const AUTH_ORIGIN =
  import.meta.env.VITE_AUTH_BASE   // 있으면 우선 사용 (예: http://localhost:8080)
  || (API_BASE.startsWith('http') ? new URL(API_BASE).origin : window.location.origin)

const loginBgStyle = computed(() => ({
  backgroundImage: `linear-gradient(rgba(0,0,0,.35), rgba(0,0,0,.35)), url(${bgImg})`,
  backgroundPosition: 'center',
  backgroundSize: 'cover',
  backgroundRepeat: 'no-repeat'
}))

/** 구글 OAuth2 시작점으로 이동 (루트 경로) */
function goGoogle() {
  const state = btoa(JSON.stringify({ back: location.pathname + location.search }))

  const params = new URLSearchParams({
    client_id: import.meta.env.VITE_GOOGLE_CLIENT_ID,                 // ✔️ .env에 설정
    redirect_uri: `${window.location.origin}/auth/callback`,          // ✔️ 프론트 콜백
    response_type: 'code',
    scope: 'openid email profile',
    access_type: 'offline',
    state,
    // prompt: 'consent' // 필요 시
  })

  window.location.assign(`https://accounts.google.com/o/oauth2/v2/auth?${params.toString()}`)
}

</script>

<style scoped>
@font-face {
  font-family: 'Cafe24ClassicType';
  src:
    url('../assets/fonts/Cafe24Classictype-v1.1.woff2') format('woff2'),
    url('../assets/fonts/Cafe24Classictype-v1.1.woff')  format('woff');
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}
.login-page { font-family: 'Cafe24ClassicType','Noto Sans KR',system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;
  min-height:100vh; display:grid; place-items:center; }
.card { position:relative; overflow:visible; width:min(560px,92vw); background:rgba(0,0,0,.65); color:#fff;
  border-radius:20px; padding:32px 36px; text-align:center; box-shadow:0 12px 40px rgba(0,0,0,.35); }
.logo-img { width:160px; height:auto; display:block; margin:6px auto 12px; }
.headline { font-size:18px; margin:6px 0 4px; }
.caption  { font-size:13px; opacity:.9; margin-bottom:16px; }
.google-btn { width:100%; padding:12px 16px; border-radius:12px; border:1px solid rgba(255,255,255,.35);
  background:#fff; color:#111; font-weight:700; cursor:pointer; }
.google-btn:hover{ background:#f3f3f3; }
.warn{ margin-top:10px; font-size:12px; color:#ffd8d8; opacity:.95; }
.ham-mascot{ position:absolute; top:-56px; right:-10px; width:150px; height:auto; pointer-events:none; user-select:none;
  filter:drop-shadow(0 8px 14px rgba(0,0,0,.35)); z-index:2; }
@media (max-width:1024px){ .ham-mascot{ top:-44px; right:-8px; width:140px; } }
@media (max-width:768px){ .ham-mascot{ top:-36px; right:-6px; width:124px; } }
@media (max-width:480px){ .ham-mascot{ top:-28px; right:-4px; width:110px; } }
</style>
