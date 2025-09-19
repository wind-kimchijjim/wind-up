<template>
  <div class="chat-page">
    <!-- 1) 좌측: 선반 + 사이드 메뉴 -->
    <aside class="sidebar">
      <div class="shelf"></div>
    </aside>

    <!-- 2) 가운데: 데코(조명 + 의자위 햄스터) -->
    <div class="decor-rail" aria-hidden="true">
      <img :src="img.light"    alt="" class="dec dec-light" />
      <img :src="img.chairham" alt="" class="dec dec-chairham" />
    </div>

    <!-- 3) 우측: 메인 대화 영역 -->
    <main class="stage">
      <section ref="scrollBox" class="chat-area">
        <!-- 웰컴 버블 (둥근 사각형, 꼬리 없음) -->
        <div class="msg bot">
          <div class="bubble">
            <p>안녕하세요 존이에요 🐹</p>
            <p>상황·분위기·맛을 말해주면 딱 맞는 와인을 골라드릴게요!</p>
            <p class="hint">예: 친구랑 해변에서 마실 상큼한 와인 추천해줘</p>
          </div>
        </div>

        <!-- 메시지들 -->
        <div v-for="(m,idx) in messages" :key="idx" class="msg" :class="m.role">
          <div class="bubble" v-html="m.text"></div>
        </div>

        <!-- 추천 카드 -->
        <div v-if="cards.length" class="cards-row">
          <WineCard
            v-for="c in cards"
            :key="c.id"
            v-bind="c"
            clickable
            @detail="goDetail"
            @click="goDetail"
          />
        </div>
      </section>

      <!-- 빠른 질문 -->
      <section class="quick-tags">
        <button v-for="(q,i) in quick" :key="i" class="tag" @click="useQuick(q)">
          {{ q }}
        </button>
      </section>

      <!-- 입력창 -->
      <section class="composer">
        <input
          v-model="draft"
          type="text"
          :placeholder="placeholder"
          @keydown.enter="send"
        />
        <button class="send" @click="send">
          <img :src="img.sendIcon" alt="send"/>
        </button>
      </section>
    </main>

    <!-- 전역 바닥 -->
    <div class="floor-global" aria-hidden="true"></div>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import WineCard from '@/components/WineCard.vue'

/* 에셋 */
import light     from '@/assets/chat_bot/light.png'
import chairham  from '@/assets/chat_bot/chairham.png'
import sendIcon    from '@/assets/chat_bot/sendIcon.png'
const img = { light, chairham, sendIcon }

import { onMounted, onUnmounted } from 'vue'

const route = useRoute()

onMounted(() => {
  document.body.style.overflow = 'hidden'
  
  // 라우터 쿼리에서 메시지가 있으면 자동으로 전송
  const initialMessage = route.query.message
  if (initialMessage) {
    draft.value = initialMessage
    // 잠시 후 자동으로 전송
    setTimeout(() => {
      send()
    }, 100)
  }
})
onUnmounted(() => {
  document.body.style.overflow = ''
})

/* 텍스트/태그 */
const sideChips = [
  '크리스마스에 …', '쓰지 않은 와인 …', '저녁에 마실 와인 …',
  '입문자용 와인 …', '데이트할 때 좋은 …', '와인 추천 …'
]
const quick = [
  '# 해산물에 어울리는 상큼한 화이트',
  '# 친구들과 피크닉용 로제',
  '# 스테이크에 맞는 탄닌 탄탄 레드'
]
const placeholder = 'ex) 친구랑 해변에서 마실 상큼한 와인 추천해줘'

/* 상태 */
const messages = ref([])
const draft = ref('')
const cards = ref([])

/* 액션 */
function useQuick(text) { draft.value = text.replace(/^#\s?/, '') }
function scrollToBottom() {
  nextTick(() => {
    const el = document.querySelector('.chat-area')
    el && (el.scrollTop = el.scrollHeight)
  })
}

/* 더미 응답 */
function mockReply(userText) {
  messages.value.push({
    role: 'bot',
    text: `요청을 이해했어요 🍷<br/><small>(${userText})</small><br/>분위기와 맛을 반영해 3가지를 추천할게요. 아래 카드를 확인해봐!`
  })
  cards.value = [
    { id: 1, type: '레드',     name: '알피노',         rating: 4.3, price: 32900, image: 'https://picsum.photos/seed/red/480/320' },
    { id: 2, type: '스파클링', name: '브리오 스푸만테', rating: 4.7, price: 34200, image: 'https://picsum.photos/seed/spark/480/320' },
    { id: 3, type: '화이트',   name: '디아볼로',       rating: 4.1, price: 26900, image: 'https://picsum.photos/seed/white/480/320' },
  ]
  scrollToBottom()
}
function send() {
  const text = draft.value.trim()
  if (!text) return
  messages.value.push({ role: 'user', text })
  draft.value = ''
  scrollToBottom()
  setTimeout(() => mockReply(text), 300)
}

/* 카드 클릭/상세 */
function goDetail(id){
  console.log('go detail:', id)
}
</script>

<style>
:root{
  --ivory:#f8f1e4;
  --ivory-2:#efe6d8;   /* 남겨둠(필요 시 그라데이션 복귀용) */
  --brown:#3e2f2f;
  --brown-2:#5a4242;
  --chip:#e9ecef;
  --text:#1d1d1f;
  --floor-h: 64px;     /* 바닥 높이 */
}
</style>

<style scoped>
/* ===== 레이아웃: 3컬럼(사이드바 / 데코 / 메인) ===== */
.chat-page{
  position: relative;
  display: grid;
  grid-template-columns: 240px 130px 1fr;
  gap: 0;
  min-height: calc(100vh - 64px);
  margin-top: 70px;
  background: var(--ivory);
  color: var(--text);
  font-family: 'ONEMobileLight', sans-serif;
}

/* 전역 바닥 */
.floor-global{
  position: absolute;
  left: 0; right: 0; bottom: 0;
  height: var(--floor-h);
  background: #443333;
  z-index: 4;
}

/* ---- 1) 사이드바 ---- */
.sidebar{
  background:#514040;
  padding: 16px 12px calc(8px + var(--floor-h));
  position: relative;
  z-index: 3;
  overflow: visible;
}
.shelf{
  background: #432f2f url('@/assets/chat_bot/wines.png') center/contain no-repeat;
  border-radius:12px;
  width:100%;
  height:190px;
}

/* ---- 2) 데코 레일 ---- */
.decor-rail{
  position: relative; 
  overflow: visible; 
  pointer-events: none; 
  z-index: 6;
  --dec-offset: 12px;
}
.dec{ 
  position: absolute;
  user-select: none; 
  left: 50%; 
  transform: translateX(-50%); 
}
.dec-light{ 
  top: 0px; 
  height: 190px; 
}
.dec-chairham{ 
  bottom: 30px; 
  height: 300px; 
}

/* ---- 3) 메인 ---- */
.stage{
  /* 입력창을 바닥과 더 가깝게 */
  padding: 24px 32px calc(6px + var(--floor-h));
  display:flex; flex-direction:column;
  position: relative; z-index: 5;
}

/* 채팅영역: 페이지 배경과 동일한 톤, 테두리/그라데이션 제거 */
.chat-area{
  background: var(--ivory);
  border-radius: 12px;     /* 완전 일체화 원하면 0 */
  padding: 18px;
  height: 56vh;            /* 살짝 키워 공간 채움 */
  overflow:auto;
  box-shadow: none;
  border: none;
}

.msg{ display:flex; gap:10px; margin: 10px 4px; align-items:flex-end; }
.msg.user{ justify-content:flex-end; }

/* 둥근 사각형 버블 (봇/유저 색만 살짝 다르게) */
.msg .bubble{
  background: #fff;
  border:1px solid rgba(60,40,40,.08);
  padding:12px 14px;
  border-radius:14px;
  max-width: 720px;
  box-shadow: 0 2px 4px rgba(0,0,0,.04);
}
.msg.user .bubble{ background:hsl(50, 95%, 69%); }

/* 꼬리용 삼각형 완전 제거 */
.lamp{ display:none !important; }

.hint{ color:#7a6f67; font-size:12px; margin-top:6px; }

/* 카드 행 */
.cards-row{
  display:flex; gap:18px; padding:14px 4px; margin-top: 8px; overflow-x:auto;
}

/* 태그 + 입력 */
.quick-tags{ margin: 10px 0 4px; display:flex; gap:10px; flex-wrap: wrap; }
.tag{ padding:8px 12px; border-radius:999px; background:#ebedf0; border:0; cursor:pointer; }
.composer{
  position: relative;             /* 버튼 absolute 기준 */
  margin-top: 8px;
  z-index: 10;
}

.composer input{
  box-sizing: border-box;
  width: 100%;
  padding: 14px 56px 14px 16px;   /* 오른쪽 공간 확보 */
  border: 1.5px solid #cbb8a2;
  border-radius: 999px;
  background: #fff;
  outline: none;
  color: var(--text);
}

/* 버튼은 composer 내부일 때만 스타일 지정 (전역 오염 방지) */
.composer button.send{
  position: absolute;
  right: 10px;
  top: 50%;
  transform: translateY(-50%);
  width: 36px;
  height: 36px;
  padding: 0;
  border: 0;
  background: transparent;
  display: grid;
  place-items: center;
  cursor: pointer;
  appearance: none;               /* 브라우저 기본 제거 */
}

.composer button.send img{
  width: 18px;
  height: 18px;
  object-fit: contain;
  filter: none;                   /* 아이콘 원본 색 */
}

/* 반응형(선택) */
@media (max-width: 1200px){
  .dec-light{ height: 170px; }
  .dec-chairham{ height: 220px; }
}
</style>
