<template>
  <div class="setup-page" :style="setupBgStyle">
    <div class="card">
      <h2>환영합니다! {{ displayName }}님 🎉</h2>
      <p class="desc">닉네임과 프로필 사진은 랜덤으로 지정됩니다. (각 3회 변경 가능)</p>
      <div class="panel">
        <!-- 아바타 -->
        <div class="avatar-box">
          <div class="avatar-wrap">
            <!-- 원형 마스크 내부에 아바타만 클리핑 -->
            <div class="avatar-mask">
              <Avatar
                class="avatar-svg"
                :size="96"
                :name="avatarSeed"
                :variant="variant"
                :colors="colors"
                :square="false"
              />
            </div>

            <!-- 새로고침 버튼: 원 우하단 -->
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
            <!-- 버튼 바로 아래 카운터 -->
            <span class="counter avatar-counter">{{ avatarCnt }} / 3</span>
          </div>
        </div>

        <!-- 닉네임 -->
        <div class="nick-box">
          <div class="label">닉네임</div>

          <div class="nick-row">
            <span class="nickname-pill" :title="nickname">{{ nickname }}</span>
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
import Avatar from 'vue-boring-avatars'

import bgImg       from '@/assets/SignUp_Login/background.jpg'
import refreshIcon from '@/assets/SignUp_Login/Refresh.png'

const setupBgStyle = computed(() => ({
  backgroundImage: `linear-gradient(rgba(0,0,0,.35), rgba(0,0,0,.35)), url(${bgImg})`,
  backgroundPosition: 'center',
  backgroundSize: 'cover',
  backgroundRepeat: 'no-repeat'
}))

const adjectives = ['벨벳','산딸기','은은한','풍성한','기분좋은','짭짤한','달큰한']
const nouns = ['타닌','바디','아로마','부케','루비','스파클','테루아']
const rp = (a)=>a[Math.floor(Math.random()*a.length)]
const randomNickname = ()=> `${rp(adjectives)} ${rp(nouns)}`

const auth = useAuthStore()
const router = useRouter()

/* 닉네임/표시명 */
const nickCnt = ref(0)
const avatarCnt = ref(0)
const nickname = ref(auth.user?.nickname || randomNickname())
const displayName = computed(() => auth.user?.name || auth.user?.email?.split('@')[0] || 'WindUp Guest')

/* Boring Avatars 설정 */
const colors  = ["#92A1C6","#146A7C","#F0AB3D","#C271B4","#C20D90"]
const variant = ref("beam") // marble | beam | pixel | sunset | ring | bauhaus
const avatarSeed = ref(auth.user?.avatar || (displayName.value || nickname.value)) // 시드 문자열

/* 변경 제한 */
const canAvatar = computed(() => avatarCnt.value < 3)
const canNick   = computed(() => nickCnt.value < 3)

/* 닉네임 섞기 */
function shuffleNick(){
  if (!canNick.value) return
  nickname.value = randomNickname()
  nickCnt.value++
}

/* 아바타 섞기(시드 변경) */
function shuffleAvatar(){
  if (!canAvatar.value) return
  avatarSeed.value = `${nickname.value}-${Math.random().toString(36).slice(2,8)}`
  avatarCnt.value++
}

/* 저장: 시드/variant/colors도 함께 보냄(백엔드가 저장하도록) */
function confirm() {
  auth.saveProfile({
    nickname: nickname.value,
    avatar: avatarSeed.value,     // 시드 문자열 저장
    avatarVariant: variant.value, // (선택)
    avatarColors: colors          // (선택)
  })
  router.push('/')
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

/* 배경 */
.setup-page {
  font-family: 'Cafe24ClassicType', 'Noto Sans KR', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
  min-height:100vh; display:grid; place-items:center;
}

/* 카드 */
.card {
  position: relative;
  overflow: visible;
  background: rgba(0, 0, 0, 0.65);
  color:#fff;
  padding-inline: 18px;
  border-radius:24px;
  width:min(500px,92vw);
  text-align:center;
  box-shadow:0 16px 44px rgba(0,0,0,.35);
  padding-block: 5px;
}

.desc { color:#eee; opacity:.95; margin:8px 0 22px; }

/* 패널 */
.panel {
  display:grid;
  grid-template-columns: 220px 1fr;
  align-items:center;
  background:#fff;
  color:#111;
  border:1px solid #eee;
  border-radius:18px;
  padding-inline: 20px;
  gap: 16px;
  margin-bottom:22px;
  box-shadow:0 10px 26px rgba(0,0,0,.12);
  padding-block: 28px;
}

/* 아바타 */
.avatar-box { display:flex; justify-content:center; }

/* 오버레이 기준점(잘라내지 않음) */
.avatar-wrap{
  position: relative;
  width: 96px;
  height: 96px;
  overflow: visible; /* 버튼/카운터가 밖으로 나와도 보이게 */
}

/* 실제 원형 마스크 */
.avatar-mask{
  width: 100%;
  height: 100%;
  border-radius: 50%;
  overflow: hidden;               /* Avatar만 동그랗게 클리핑 */
  border: 2px solid #e5e5e5;
  box-shadow: 0 4px 10px rgba(0,0,0,.12);
}

/* SVG를 마스크에 꽉 채우기 */
.avatar-svg{
  width: 100%;
  height: 100%;
  display: block;
}

/* 새로고침 버튼: 우하단 (배경색/그림자는 필요시 추가) */
.refresh-btn{
  position: absolute;
  right: -8px;                 /* 살짝 바깥 */
  bottom: -8px;
  width: 20px;
  height: 20px;
  padding: 6px;                /* 칩 두께 */
  cursor: pointer;
  user-select: none;
  -webkit-user-drag: none;
  z-index: 3;
}
.refresh-btn.disabled{ opacity:.45; cursor:not-allowed; pointer-events:none; }

/* 카운터(아바타): 버튼 바로 아래, 10px */
.counter{ font-size:10px; color:#6b6b6b; line-height:1; }
.avatar-counter{
  position: absolute;
  right: -6px;    /* 버튼의 오른쪽 라인에 거의 맞춤 */
  bottom: -14px;  /* -12 ~ -8 사이로 미세조정 가능 */
  z-index: 2;
}

/* 닉네임 영역 */
.nick-box { text-align:left; }
.label{ font-size:14px; color:#666; margin:0 0 6px 0; }

.nick-row{ display:flex; align-items:center; gap:8px; }

.nickname-pill{
  display:inline-flex; align-items:center;
  max-width:313px;
  min-height:40px;
  padding:8px 12px;
  background:#f3e5d6;
  border-radius:10px;
  font-weight:800;
  font-size:18px;
  color:#111;
  white-space:nowrap; overflow:hidden; text-overflow:ellipsis;
}

.refresh-inline{
  width:20px; height:20px;
  cursor:pointer; user-select:none; -webkit-user-drag:none;
  filter: drop-shadow(0 2px 4px rgba(0,0,0,.15));
}
.refresh-inline.disabled{ opacity:.35; cursor:not-allowed; filter:grayscale(100%); }

/* 닉 카운터: 10px, 아이콘과 더 붙이기 */
.nick-counter{
  font-size:10px;
  line-height:1;
  margin-left:-4px; /* 아이콘과 간격 좁힘(-2 ~ -8px 미세조정) */
}

/* 안내문 */
.panel-hint{ margin:6px 0 0 0; font-size:11px; color:#6b6b6b; }

/* 버튼 */
.primary{
  width:100%; padding:14px 18px; font-size:16px; font-weight:800;
  background:#342222; color:#fff; border:none; border-radius:14px; cursor:pointer;
  box-shadow:0 10px 20px rgba(0,0,0,.25);
}
.primary:hover{ background:#34222270; }

/* 반응형 */
@media (max-width: 520px){
  .panel { grid-template-columns:1fr; padding:16px; }
  .avatar-counter{ right:-4px; bottom:-12px; }
  .nickname-pill{ max-width:100%; font-size:16px; }
}
</style>
