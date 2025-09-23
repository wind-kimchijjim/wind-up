<template>
  <div class="chat-page">
    <!-- 1) 좌측: 선반 + 사이드 메뉴 -->
    <aside class="sidebar">
      <div class="shelf"></div>
    </aside>

    <!-- 2) 가운데: 데코(조명 + 의자위 햄스터) -->
    <div class="decor-rail" aria-hidden="true">
      <img :src="img.light" alt="" class="dec dec-light" />
      <img :src="img.chairham" alt="" class="dec dec-chairham" />
    </div>

    <!-- 3) 우측: 메인 대화 영역 -->
    <main class="stage">
      <section ref="scrollBox" class="chat-area">
        <!-- 웰컴 버블 (둥근 사각형, 꼬리 없음) -->
        <div class="msg bot">
          <div class="bubble">
            안녕하세요 존 햄이에요 🐹<br>
            상황·분위기·맛을 말해주면 당신이 푹 빠질만한 와인을 골라드릴게요.<br>
            <span class="hint">예: 친구랑 해변에서 마실 상큼한 와인 추천해줘</span>
          </div>
        </div>

        <!-- 메시지들 -->
        <div v-for="(m, idx) in messages" :key="idx" class="msg" :class="m.role">
          <!-- 일반 텍스트 -->
          <div v-if="!m.type" class="bubble" v-html="renderMarkdown(m.text)"></div>

          <!-- 카드 메시지 -->
          <div v-else-if="m.type === 'cards'" class="cards-row">
            <WineCard
              v-for="c in m.cards"
              :key="c.id"
              v-bind="c"
              clickable
              @detail="goDetail"
              @click="goDetail"
            />
          </div>
        </div>

        <!-- ✅ 로딩 버블 추가 위치 -->
        <div v-if="loading" class="msg bot">
          <div class="bubble hamster-typing">
            <span>🐹</span><span>🐹</span><span>🐹</span>
          </div>
        </div>
      </section>

      <section class="composer-wrap">
        <!-- 빠른 질문 -->
        <section class="quick-tags">
          <button v-for="(q, i) in quick" :key="i" class="tag" @click="useQuick(q)">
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
            <img :src="img.sendIcon" alt="send" />
          </button>
        </section>
      </section>
    </main>

    <!-- 전역 바닥 -->
    <div class="floor-global" aria-hidden="true"></div>
  </div>
</template>

<script setup>
import { ref, nextTick, watch, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import axios from 'axios'
import MarkdownIt from "markdown-it"
import WineCard from '@/components/WineCard.vue'

/* 에셋 */
import light from '@/assets/chat_bot/light.png'
import chairham from '@/assets/chat_bot/chairham.png'
import sendIcon from '@/assets/chat_bot/sendIcon.png'
const img = { light, chairham, sendIcon }

/* 페이지 스크롤 고정 */
const route = useRoute()

onMounted(async () => {
  document.body.style.overflow = 'hidden'

  try {
    const res = await axios.post('https://j13e201.p.ssafy.io/api/v1/chat/sessions')
    sessionId.value = res.data.result.sessionId
    console.log('✅ 새 세션 생성:', sessionId.value)
    
    // 전달받은 메시지가 있다면 자동으로 전송
    const queryMessage = route.query.message
    if (queryMessage) {
      draft.value = queryMessage
      await send()
    }
  } catch (err) {
    console.error('❌ 세션 생성 실패:', err)
  }
})

onUnmounted(() => {
  document.body.style.overflow = ''
})

/* 텍스트/태그 */
const quick = [
  '# 해산물에 어울리는 상큼한 화이트',
  '# 친구들과 피크닉용 로제',
  '# 스테이크에 맞는 탄닌 탄탄 레드'
]
const placeholder = 'ex) 친구랑 해변에서 마실 상큼한 와인 추천해줘'

/* 상태 */
const messages = ref([])
const draft = ref('')
const loading = ref(false)
const sessionId = ref(null)

const md = new MarkdownIt({
  html: true,
  breaks: true // 엔터를 <br>로
})

function renderMarkdown(text) {
  return md.render(text)
}

function preprocessText(text) {
  // 마지막 줄바꿈(\n) 제거 후, 나머지 줄바꿈은 <br>로 변환
  return text.replace(/\n+$/, '').replace(/\n/g, '<br>');
}

watch(messages, () => {
  scrollToBottom()
})

/* 공통 */
function useQuick(text) {
  draft.value = text.replace(/^#\s?/, '')
  send()
}
function scrollToBottom() {
  nextTick(() => {
    const el = document.querySelector('.chat-area')
    if (el && el.lastElementChild) {
      el.lastElementChild.scrollIntoView({ behavior: 'smooth', block: 'end' })
    }
  })
}


/* ✅ 서버 호출로 바꾼 send() */
async function send() {
  console.log('📩 send() 실행됨') // 디버깅 로그

  const text = draft.value.trim()
  if (!text) return console.log('❌ draft 비어있음, 종료')

  // 유저 메시지 추가
  messages.value.push({ role: 'user', text })
  draft.value = ''
  scrollToBottom()

  // 🔴 로딩 시작
  loading.value = true

  try {
    const res = await axios.post(
      `https://j13e201.p.ssafy.io/api/v1/chat/sessions/${sessionId.value}/messages`,      {
        message: text,
      }
    )

    console.log('✅ 서버 응답:', res.data)

    // Spring에서 BaseResponse 구조
    const data = res.data.result

    if (data.aiResponse) {
      messages.value.push({ role: 'bot', text: data.aiResponse })
    }

    if (data.needsWineRecommendation && data.wineRecommendations) {

      // 카드도 메시지 안에 추가
      messages.value.push({
        role: 'bot',
        type: 'cards',
        cards: data.wineRecommendations.slice(0, 4).map((w) => ({
          id: w.wineId,
          name: w.name,
          type: w.type,
          rating: w.rating,
          price: w.price,
          imgUrl: w.imgUrl,
          vintage: w.vintage,
        }))
      })
      scrollToBottom()
    }
  } catch (err) {
    console.error('❌ API 호출 에러:', err)
    messages.value.push({ role: 'bot', text: '🚨 서버 연결에 실패했어요.' })
  }  finally {
    // 🟢 로딩 종료
    loading.value = false
    scrollToBottom()
  }
}

/* 카드 클릭 */
function goDetail(id) {
  console.log('go detail:', id)
}
</script>

<style>
:root {
  --ivory: #f8f1e4;
  --ivory-2: #efe6d8; /* 남겨둠(필요 시 그라데이션 복귀용) */
  --brown: #3e2f2f;
  --brown-2: #5a4242;
  --chip: #e9ecef;
  --text: #1d1d1f;
  --floor-h: 64px; /* 바닥 높이 */
}
</style>

<style scoped>
/* ===== 레이아웃: 3컬럼(사이드바 / 데코 / 메인) ===== */
.chat-page {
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
.floor-global {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  height: var(--floor-h);
  background: #443333;
  z-index: 1;
}

/* ---- 1) 사이드바 ---- */
.sidebar {
  background: #514040;
  padding: 16px 12px calc(8px + var(--floor-h));
  position: relative;
  z-index: 3;
  overflow: visible;
}
.shelf {
  background: #432f2f url('@/assets/chat_bot/wines.png') center/contain no-repeat;
  border-radius: 12px;
  width: 100%;
  height: 190px;
}

/* ---- 2) 데코 레일 ---- */
.decor-rail {
  position: relative;
  overflow: visible;
  pointer-events: none;
  z-index: 6;
  --dec-offset: 12px;
}
.dec {
  position: absolute;
  user-select: none;
  left: 50%;
  transform: translateX(-50%);
}
.dec-light {
  top: 0px;
  height: 190px;
}
.dec-chairham {
  bottom: 30px;
  height: 300px;
}

/* ---- 3) 메인 ---- */
.stage {
  padding: 24px 32px calc(6px + var(--floor-h));
  display: flex;
  flex-direction: column;
  position: relative;
  z-index: 5;
  height: 100%;
}

/* 채팅영역 */
.chat-area {
  background: transparent;
  border-radius: 12px;
  padding: 16px;
  height: 66vh;
  overflow: auto;
  box-shadow: none;
  border: none;
  scroll-behavior: smooth;
}

.msg {
  display: flex;
  gap: 10px;
  margin: 10px 4px;
  align-items: flex-end;
}
.msg.user {
  justify-content: flex-end;
}

/* 버블 */
.msg .bubble {
  line-height: 1.6;
  font-size: 15px;
  background: #fff;
  border: 1px solid rgba(60, 40, 40, 0.08);
  padding: 12px 14px;
  border-radius: 14px;
  max-width: 720px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.04);
  /* white-space: pre-line;   */
}

.msg.user .bubble {
  background: hsl(50, 95%, 69%);
}

:deep(.msg .bubble p) {
  margin:0;
}

.hint {
  color: #7a6f67;
  font-size: 12px;
  margin-top: 6px;
}

/* 카드 행 */
.cards-row {
  display: flex;
  gap: 18px;
  padding: 14px 4px;
  margin-top: 8px;
  overflow-x: auto;
}

/* 태그 + 입력 */
.quick-tags {
  display: flex;
  gap: 10px;
  overflow-x: auto;     /* ⬅ 창이 좁아도 가로 스크롤 */
  white-space: nowrap;  /* ⬅ 줄바꿈 방지 */
  padding-bottom: 4px;
  background: transparent;
}

.quick-tags::-webkit-scrollbar {
  height: 6px;          /* 스크롤바 얇게 */
}
.tag {
  padding: 8px 12px;
  border-radius: 999px;
  background: #ebedf0;
  border: 0;
  cursor: pointer;
    font-family: 'ONEMobileLight', sans-serif;  
  font-size: 14px;                            
  color: #333;                               
}

.composer-wrap {
  position: sticky;   /* 또는 fixed */
  bottom: 0;
  background: transparent;
  padding: 8px 12px 12px;   /* 필요하면 여백 */
  z-index: 100;        /* 위에 올라오도록 */

  display: flex;
  flex-direction: column;
  gap: 10px;
}

.composer {
  position: relative;  /* 버튼 위치 조정을 위해 유지 */
}

.composer input {
  box-sizing: border-box;
  width: 100%;
  padding: 14px 56px 14px 16px;
  border: 1.5px solid #cbb8a2;
  border-radius: 999px;
  background: #fff;
  outline: none;
  color: var(--text);
}

.composer button.send {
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
  appearance: none;
  z-index: 100;
}

.composer button.send img {
  width: 18px;
  height: 18px;
  object-fit: contain;
}

/* 로딩햄 */
.hamster-typing {
  display: flex;
  gap: 6px;
  align-items: flex-end;
}

.hamster-typing span {
  display: inline-block;
  font-size: 22px;
  line-height: 1;
  animation: bounce 0.6s infinite;
}

.hamster-typing span:nth-child(2) { animation-delay: 0.2s; }
.hamster-typing span:nth-child(3) { animation-delay: 0.4s; }

@keyframes bounce {
  0%, 80%, 100% { transform: translateY(0); }
  40% { transform: translateY(-6px); }
}
</style>
