<template>
  <div class="setup-page" :style="setupBgStyle">
    <div class="card">
      <h2>환영합니다! {{ displayName }}님 🎉</h2>
      <p class="desc">랜덤으로 지정된 닉네임과 프로필로 시작합니다.</p>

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
          </div>
        </div>

        <!-- 닉네임 -->
        <div class="nick-box">
          <div class="label">닉네임</div>
          <div class="nick-row">
            <span class="nickname-pill" :title="nickname">{{ nickname }}</span>
          </div>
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

import bgImg from '@/assets/SignUp_Login/background.jpg'

/* ===== 배경 스타일 ===== */
const setupBgStyle = computed(() => ({
  backgroundImage: `linear-gradient(rgba(0,0,0,.35), rgba(0,0,0,.35)), url(${bgImg})`,
  backgroundPosition: 'center',
  backgroundSize: 'cover',
  backgroundRepeat: 'no-repeat'
}))

/* ===== 랜덤 닉네임 생성 ===== */
const adjectives = ['벨벳','산딸기','은은한','풍성한','기분좋은','짭짤한','달큰한']
const nouns = ['타닌','바디','아로마','부케','루비','스파클','테루아']
const rp = (a)=>a[Math.floor(Math.random()*a.length)]
const randomNickname = ()=> `${rp(adjectives)} ${rp(nouns)}`

const auth = useAuthStore()
const router = useRouter()

/* 최초 진입 시 한 번만 값 확정:
   - 이미 auth.user에 저장된 값이 있으면 그대로 사용
   - 없으면 랜덤 생성 후 confirm() 때 저장 */
const nickname = ref(auth.user?.nickname || randomNickname())
const displayName = computed(() =>
  auth.user?.name || auth.user?.email?.split('@')[0] || 'WindUp Guest'
)

/* ===== Boring Avatars 설정 ===== */
const colors  = ["#92A1C6","#146A7C","#F0AB3D","#C271B4","#C20D90"]
const variant = ref("beam") // marble | beam | pixel | sunset | ring | bauhaus

// 아바타 시드: 사용자에 저장된 값이 있으면 사용, 없으면 닉네임 기반 랜덤 시드 1회 생성
const avatarSeed = ref(
  auth.user?.avatar || `${nickname.value}-${Math.random().toString(36).slice(2,8)}`
)

/* ===== 저장 ===== */
function confirm() {
  auth.saveProfile({
    nickname: nickname.value,
    avatar: avatarSeed.value,     // 시드 문자열 저장
    avatarVariant: variant.value, // (선택)
    avatarColors: colors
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
  overflow: visible;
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
  .nickname-pill{ max-width:100%; font-size:16px; }
}
</style>
