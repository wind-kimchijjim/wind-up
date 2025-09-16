<template>
  <div class="setup-page" :style="setupBgStyle">
    <div class="card">
      <h2>환영합니다! {{ displayName }}님 🎉</h2>
      <p class="desc">닉네임과 프로필 사진은 랜덤으로 지정됩니다. (각 3회 변경 가능)</p>

      <div class="panel">
        <!-- 아바타 -->
        <div class="avatar-box">
          <img :src="avatar" alt="avatar" class="avatar-img" />
          <!-- 새로고침 아이콘(오른쪽 아래) -->
          <img
            :src="refreshIcon"
            class="refresh-btn"
            :class="{ disabled: !canAvatar }"
            :title="`프로필 변경 (${avatarCnt}/3)`"
            role="button"
            tabindex="0"
            :aria-disabled="!canAvatar"
            @click="shuffleAvatar"
            @keydown.enter.prevent="shuffleAvatar"
            @keydown.space.prevent="shuffleAvatar"
            alt=""
            aria-hidden="false"
          />
          <span class="counter avatar-counter">{{ avatarCnt }} / 3</span>
        </div>

        <!-- 닉네임 -->
        <div class="nick-box">
          <div class="label">닉네임</div>
          <div class="nick-row">
            <span class="nickname-pill">{{ nickname }}</span>
            <img
              :src="refreshIcon"
              class="refresh-inline"
              :class="{ disabled: !canNick }"
              :title="`닉네임 변경 (${nickCnt}/3)`"
              role="button"
              tabindex="0"
              :aria-disabled="!canNick"
              @click="shuffleNick"
              @keydown.enter.prevent="shuffleNick"
              @keydown.space.prevent="shuffleNick"
              alt=""
              aria-hidden="false"
            />
            <span class="counter nick-counter">{{ nickCnt }} / 3</span>
          </div>

          <p class="panel-hint">※ 각각 최대 3번까지 변경 가능합니다</p>
        </div>
      </div>

      <button class="primary" @click="confirm">이걸로 결정하고 시작하기</button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

import avatar1 from '@/assets/avatars/avatar1.png'
import avatar2 from '@/assets/avatars/avatar2.png'
import avatar3 from '@/assets/avatars/avatar3.png'
import avatar4 from '@/assets/avatars/avatar4.png'
import bgImg       from '@/assets/SignUp_Login/background.jpg'
import refreshIcon from '@/assets/SignUp_Login/Refresh.png'

const setupBgStyle = computed(() => ({
  backgroundImage: `linear-gradient(rgba(0,0,0,.35), rgba(0,0,0,.35)), url(${bgImg})`,
  backgroundPosition: 'center',
  backgroundSize: 'cover',
  backgroundRepeat: 'no-repeat'
}))

const avatars = [avatar1, avatar2, avatar3, avatar4]
const adjectives = ['벨벳','산딸기','은은한','풍성한','기분좋은','짭짤한','달큰한']
const nouns = ['타닌','바디','아로마','부케','루비','스파클','테루아']
const rp = (a)=>a[Math.floor(Math.random()*a.length)]
const randomNickname = ()=> `${rp(adjectives)} ${rp(nouns)}`

const auth = useAuthStore()
const router = useRouter()

const nickCnt = ref(0)
const avatarCnt = ref(0)
const nickname = ref(auth.user?.nickname || randomNickname())
const avatar = ref(auth.user?.avatar || rp(avatars))
const displayName = computed(() => auth.user?.name || auth.user?.email?.split('@')[0] || 'WindUp Guest')

const canAvatar = computed(() => avatarCnt.value < 3)
const canNick   = computed(() => nickCnt.value < 3)

function shuffleNick(){
  if (!canNick.value) return
  nickname.value = randomNickname()
  nickCnt.value++
}
function shuffleAvatar(){
  if (!canAvatar.value) return
  avatar.value = rp(avatars)
  avatarCnt.value++
}

function confirm() {
  auth.saveProfile({ nickname: nickname.value, avatar: avatar.value })
  router.push('/')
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

/* 배경: 로그인과 동일 */
.setup-page {
  font-family: 'Cafe24ClassicType', 'Noto Sans KR', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
  min-height:100vh; display:grid; place-items:center;
}

.card {
  background: rgba(0, 0, 0, 0.65);
  color:#fff;
  padding:28px 32px;
  border-radius:20px;
  width:min(560px,92vw);
  text-align:center;
  box-shadow:0 12px 40px rgba(0,0,0,.35);
}

.desc { color:#eee; opacity:.95; margin:6px 0 16px; }

/* === 패널: 흰 배경 + 검은 텍스트 === */
.panel {
  display:grid; grid-template-columns:1fr 1fr; gap:16px;
  background:#fff;                 /* 흰 배경 */
  color:#111;                      /* 패널 안 텍스트 전부 검은색 */
  border:1px solid #eee;
  border-radius:16px; padding:16px; margin-bottom:18px;
}

/* 아바타/닉네임 박스 공통 */
.avatar-box, .nick-box { position: relative; }

/* 아바타 */
.avatar-img{
  width:96px; height:96px; border-radius:50%;
  object-fit:cover; border:2px solid #e5e5e5;
  margin: 0 auto;
}

/* 아바타 새로고침 버튼 + 카운터 */
.refresh-btn{
  position:absolute; right:-6px; bottom:-6px;
  width:32px; height:32px; padding:6px; border-radius:50%;
  background:#0000008c;           /* 진한 배경 */
  box-shadow:0 4px 10px rgba(0,0,0,.25);
  cursor:pointer; user-select:none; -webkit-user-drag:none;
}
.refresh-btn:hover { background:#000000a6; }
.refresh-btn.disabled{ opacity:.35; cursor:not-allowed; pointer-events:none; filter:grayscale(100%); }

.counter{ font-size:12px; color:#6b6b6b; }
.avatar-counter{ position:absolute; right:-2px; bottom:-22px; } /* 아이콘 아래 '2 / 3' */

/* 닉네임 레이블/칩/아이콘 */
.label{ font-size:14px; color:#666; margin-bottom:6px; }
.nick-row{ display:flex; align-items:center; gap:8px; }

.nickname-pill{
  display:inline-block;
  padding:8px 12px;
  background:#f3e5d6;             /* 연한 베이지 */
  border-radius:8px;
  font-weight:700;
  color:#111;                      /* 진한 글자 */
}

.refresh-inline{
  width:24px; height:24px;
  cursor:pointer; user-select:none; -webkit-user-drag:none;
  filter: drop-shadow(0 2px 4px rgba(0,0,0,.15));
}
.refresh-inline.disabled{ opacity:.35; cursor:not-allowed; filter:grayscale(100%); }

.nick-counter{ align-self:center; }

/* 패널 하단 안내 */
.panel-hint{ margin-top:6px; font-size:12px; color:#6b6b6b; }

/* 최종 버튼 */
.primary{
  width:100%; padding:14px 18px; font-size:16px; font-weight:700;
  background:#6f3a2e; color:#fff; border:none; border-radius:14px; cursor:pointer;
}
.primary:hover{ background:#593024; }

/* 반응형 */
@media (max-width: 480px){
  .panel { grid-template-columns:1fr; }
}
</style>
