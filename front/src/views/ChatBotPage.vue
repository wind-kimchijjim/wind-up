<template>
  <div class="chat-page">
    <!-- 1) 좌측: 세션 목록 -->
    <!-- 사이드바 -->
    <aside class="sidebar">
      <div class="shelf"></div>

      <!-- ✅ 로그인 상태 -->
      <template v-if="auth.isLoggedIn">
        <button class="new-chat-btn" @click="newChat">+ 새 채팅</button>
        <ul class="session-list">
          <li
            v-for="s in sessions"
            :key="s.id"
            :class="{ active: s.id === sessionId }"
          >
            <span @click="loadHistory(s.id)" class="session-title">
              {{ s.title }}
            </span>
            <button class="delete-btn" @click.stop="deleteSession(s.id)">
              <i class="fa-regular fa-trash-can"></i>
            </button>
          </li>
        </ul>
      </template>

      <!-- ❌ 비회원 상태 -->
      <template v-else>
        <div class="guest-msg">
          <p>🐹 <br>로그인 하고 <br> 존 햄과의 <br>대화 기록을 남겨보세요!</p>
          <router-link to="/login" class="login-btn">로그인 하러 가기</router-link>
        </div>
      </template>
    </aside>


    <!-- 2) 가운데: 데코 -->
    <div class="decor-rail" aria-hidden="true">
      <img :src="img.light" alt="" class="dec dec-light" />
      <img :src="img.chairham" alt="" class="dec dec-chairham" />
    </div>

    <!-- 3) 우측: 메인 대화 영역 -->
    <main class="stage">
      <section ref="scrollBox" class="chat-area">
        <!-- 웰컴 버블 -->
        <div class="msg bot">
          <div class="bubble">
            안녕하세요 존 햄이에요 🐹<br>
            상황·분위기·맛을 말해주면 당신이 푹 빠질만한 와인을 골라드릴게요.<br>
            <span class="hint">예: 친구랑 해변에서 마실 상큼한 와인 추천해줘</span>
          </div>
        </div>

        <!-- 세션 대화 메시지 -->
        <div v-for="(m, idx) in messages" :key="idx" class="msg-block">
          <div class="msg" :class="m.role">
            <!-- 일반 텍스트 -->
            <div v-if="!m.type" class="bubble" v-html="renderMarkdown(m.text)"></div>

            <!-- 추천 와인 카드 -->
            <div v-if="m.type === 'cards'" class="cards-row-wrap">
              <div class="cards-row">
                <WineCard
                  v-for="c in m.cards"
                  :key="c.id"
                  v-bind="c"
                  clickable
                  @food-pairing="handleFoodPairing"
                />
              </div>

              <!-- 추천은 어땠나요? + 따봉 아이콘 -->
              <div class="actions-global">
                <div class="feedback-label">추천이<br>마음에 드시나요?</div>
                <div class="feedback-btns">
                  <button
                    :class="{ active: m.feedback === 'like' }"
                    @click="rateMessage(idx, true)"
                  >
                    <i class="fa-regular fa-thumbs-up"></i>
                  </button>
                  <button
                    :class="{ active: m.feedback === 'dislike' }"
                    @click="rateMessage(idx, false)"
                  >
                    <i class="fa-regular fa-thumbs-down"></i>
                  </button>
                </div>
              </div>
            </div>

          </div>
        </div>

        <!-- 로딩 표시 -->
        <div v-if="loading || foodLoading" class="msg bot">
          <div class="bubble hamster-typing">
            <span>🐹</span><span>🐹</span><span>🐹</span>
          </div>
        </div>
      </section>

      <!-- ✅ 빠른 질문 + 입력창 -->
      <section class="composer-wrap">
        <!-- 빠른 질문 -->
        <section class="quick-tags">
          <button v-for="(q, i) in quick" :key="i" class="tag" @click="useQuick(q)">
            {{ q }}
          </button>
        </section>
        
        <!-- 🐹 토스트 추가 -->
        <div v-if="showToast" class="toast">
          🐹 답변이 끝나고 입력할 수 있어요!
        </div>

        <!-- 입력창 -->
        <section class="composer">
          <input
            v-model="draft"
            type="text"
            :placeholder="placeholder"
            @keydown.enter.prevent="handleSend"
          />
          <button class="send" @click="handleSend">
            <img :src="img.sendIcon" alt="send" />
          </button>

        </section>
      </section>
    </main>

    <!-- ✅ 전역 바닥 -->
    <div class="floor-global" aria-hidden="true"></div>
  </div>
</template>

<script setup>
import { ref, nextTick, watch, onMounted, onUnmounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'
import MarkdownIt from "markdown-it"
import WineCard from '@/components/WineCard.vue'

/* 에셋 */
import light from '@/assets/chat_bot/light.png'
import chairham from '@/assets/chat_bot/chairham.png'
import sendIcon from '@/assets/chat_bot/sendIcon.png'
const img = { light, chairham, sendIcon }

/* 상태 */
const auth = useAuthStore()
const messages = ref([])
const draft = ref('')
const loading = ref(false)
const foodLoading = ref(false)
const sessionId = ref(localStorage.getItem('chatSessionId') || null) // ✅ 세션 로컬스토리지 저장
const sessions = ref([])
const route = useRoute()  
const router = useRouter()
const showToast = ref(false)

const quick = [
  '# 해산물에 어울리는 상큼한 화이트',
  '# 친구들과 피크닉용 로제',
  '# 스테이크에 맞는 탄닌 탄탄 레드'
]
const placeholder = 'ex) 친구랑 해변에서 마실 상큼한 와인 추천해줘'

/* Markdown 렌더러 */
const md = new MarkdownIt({ html: true, breaks: true })
function renderMarkdown(text) {
  return md.render(text)
}

/* 챗봇 응답 중 입력 막 들어가는거 방지 */
function handleSend() {
  if (loading.value || foodLoading.value) {
    showToast.value = true
    setTimeout(() => (showToast.value = false), 2000) // 2초 후 자동 닫힘
    return
  }
  send()
}

/* ===== 세션 관리 ===== */
/* ✅ 세션 목록은 API에서 지원 안 하니까 → 로컬 스토리지만 사용 */
function fetchSessions() {
  const saved = JSON.parse(localStorage.getItem('chatSessions') || '[]')
  sessions.value = saved
  console.log('📂 로컬 세션 목록:', sessions.value)
}

async function newChat() {
  try {
    const res = await axios.post('https://j13e201.p.ssafy.io/api/v1/chat/sessions', {
      title: '새 세션'
    })
    const id = res.data.result.sessionId
    const newS = { id, title: '새 세션' }

    // 로컬에 저장
    sessions.value.unshift(newS)
    localStorage.setItem('chatSessions', JSON.stringify(sessions.value))

    sessionId.value = id
    localStorage.setItem('chatSessionId', id)

    console.log('✅ 새 세션 생성:', id)

    // 👉 새 세션을 바로 불러오기
    await loadHistory(id)

  } catch (err) {
    console.error('❌ 새 세션 생성 실패:', err)
  }
}

async function loadHistory(id) {
  try {
    const res = await axios.get(
      `https://j13e201.p.ssafy.io/api/v1/chat/sessions/${id}/messages`,
      { params: { limit: 20 } }
    )
    const arr = res.data.result

    // ✅ aiResponse(m.content) + 카드 둘 다 복원
    messages.value = arr.flatMap(m => {
      const out = []

      if (m.content) {
        out.push({
          role: m.role === 'USER' ? 'user' : 'bot',
          text: m.content,
          id: m.messageId
        })
      }

      if (m.recommendWineList && m.recommendWineList.length > 0) {
        out.push({
          role: m.role === 'USER' ? 'user' : 'bot',
          type: 'cards',
          cards: m.recommendWineList.map(w => ({
            id: w.wineId,
            name: w.name,
            type: w.type,
            rating: w.rating,
            price: w.price,
            imgUrl: w.imgUrl,
            vintage: w.vintage,
          })),
          parentId: m.messageId
        })
      }

      return out
    })

    sessionId.value = id
    localStorage.setItem('chatSessionId', id)
    console.log('✅ 히스토리 로드 성공:', id)
  } catch (err) {
    console.error('❌ 히스토리 로드 실패:', err)
  }
}

/* ===== 공통 UX 함수 ===== */
function scrollToBottom() {
  nextTick(() => {
    const el = document.querySelector('.chat-area')
    if (el && el.lastElementChild) {
      el.lastElementChild.scrollIntoView({ behavior: 'smooth', block: 'end' })
    }
  })
}
watch(messages, scrollToBottom)
// 기존 watch(messages, scrollToBottom) 옆에 추가
watch(foodLoading, (val) => {
  if (val) scrollToBottom()
})
watch(() => auth.isLoggedIn, async (val) => {
  if (val) {
    try {
      const res = await axios.get("https://j13e201.p.ssafy.io/api/v1/chat/sessions")
      const serverSessions = (res.data.result || []).map(s => ({
        id: s.sessionId,
        title: s.title
      }))

      // 비회원 모드에서 쓰던 메시지가 있으면 서버에 새 세션 생성
      if (messages.value.length > 0) {
        const title = sessions.value[0]?.title || '내 첫 대화'
        const createRes = await axios.post(
          "https://j13e201.p.ssafy.io/api/v1/chat/sessions",
          { title }
        )
        const newId = createRes.data.result.sessionId

        sessionId.value = newId
        console.log("✅ 비회원 세션 → 회원 세션 전환:", newId)

        const newSession = { id: newId, title }
        sessions.value.unshift(newSession)
      }

      // ✅ 덮어쓰기 대신 합치기
      const merged = [...sessions.value, ...serverSessions].reduce((acc, cur) => {
        if (!acc.find(s => s.id === cur.id)) acc.push(cur)
        return acc
      }, [])

      sessions.value = merged
      localStorage.setItem('chatSessions', JSON.stringify(merged))
    } catch (err) {
      console.error("❌ 로그인 후 세션 동기화 실패:", err)
    }
  }
})


watch(() => auth.isLoggedIn, (val) => {
  if (!val) {
    // 세션 목록은 유지, UI에서만 숨김
    sessionId.value = null
    messages.value = []

    localStorage.removeItem('chatSessionId'
      
    )
    console.log('🚨 로그아웃됨: 비회원 모드로 전환')
    // 👉 여기서 newChat()도 굳이 안 돌려도 됨
  }
})

/* 퀵 태그: draft에 넣고 바로 전송 */
function useQuick(text) {
  // draft에 값 넣고
  draft.value = text.replace(/^#\s?/, '')

  // 바로 user 메시지로 push
  // messages.value.push({ role: 'user', text: draft.value })

  // send 실행
  nextTick(() => send())
}

/* ===== 메시지 전송 ===== */
async function send() {
  console.log('📩 send() 실행됨')

  const text = draft.value.trim()
  if (!text) return console.log('❌ draft 비어있음, 종료')

  loading.value = true

  try {
    // ✅ 세션이 없으면 먼저 만들기
    if (!sessionId.value) {
      await newChat()
    }

    // ✅ 이제 사용자 입력 버블 추가
    messages.value.push({ role: 'user', text })
    draft.value = ''
    scrollToBottom()

    // 첫 메시지일 경우 → 세션 제목 갱신
    if (
      sessions.value.length > 0 &&
      sessions.value[0].id === sessionId.value &&
      sessions.value[0].title === '새 세션'
    ) {
      const cleanTitle = text.replace(/[#\n]/g, '').trim()
      sessions.value[0].title = cleanTitle.length > 12
        ? cleanTitle.slice(0, 12) + '...'
        : cleanTitle
      localStorage.setItem('chatSessions', JSON.stringify(sessions.value))
    }

    // ✅ 서버 요청
    const res = await axios.post(
      `https://j13e201.p.ssafy.io/api/v1/chat/sessions/${sessionId.value}/messages`,
      { message: text }
    )
    console.log('✅ 서버 응답:', res.data)

    const data = res.data.result

    // ✅ 1. 추천 이유(aiResponse) 출력
    if (data.aiResponse) {
        messages.value.push({
        role: 'bot',
        text: data.aiResponse,
        id: data.messageId   // ✅ 추천 이유에만 messageId 저장
      })
    }

    // ✅ 2. 추천 와인 카드 출력
    if (data.wineRecommendations && data.wineRecommendations.length > 0) {
      messages.value.push({
        role: 'bot',
        type: 'cards',
        cards: data.wineRecommendations.slice(0, 4).map(w => ({
          id: w.wineId,
          name: w.name,
          type: w.type,
          rating: w.rating,
          price: w.price,
          imgUrl: w.imgUrl,
          vintage: w.vintage,
        })),
      parentId: data.messageId
      })
    }

  } catch (err) {
    console.error('❌ API 호출 에러:', err)
    messages.value.push({ role: 'bot', text: '🚨 서버 연결에 실패했어요.' })
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

/* 음식 추천 */
async function handleFoodPairing(wineId) {
  try {
    foodLoading.value = true   // 🍴 로딩 시작
    const res = await axios.get(
      `https://j13e201.p.ssafy.io/api/v1/chat/sessions/${sessionId.value}/wines/${wineId}/food-pairing`
    )
    const data = res.data.result
    if (data.aiResponse) {
      messages.value.push({ role: 'bot', text: data.aiResponse })
    }
  } catch (err) {
    console.error('❌ 음식 추천 API 에러:', err)
    messages.value.push({ role: 'bot', text: '🚨 음식 추천을 가져오지 못했어요.' })
  } finally {
    foodLoading.value = false  // 🍴 로딩 끝
    scrollToBottom()
  }
}

/* 메시지 평가 */
async function rateMessage(index, isLike) {
  const msg = messages.value[index]

  // ✅ 카드면 parentId, 텍스트면 id
  const messageId = msg.id || msg.parentId
  if (!messageId) {
    console.error("❌ messageId 없음, 서버 요청 불가")
    return
  }

  try {
    // ✅ messageId를 path로 전달
    const res = await axios.post(
      "https://j13e201.p.ssafy.io/api/v1/chat/messages/like",
      { messageId,isLike }
    )
    console.log("👍 평가 완료:", res.data)

    // ✅ 자동 토글 반영
    if (isLike) {
      msg.feedback = msg.feedback === 'like' ? null : 'like'
    } else {
      msg.feedback = msg.feedback === 'dislike' ? null : 'dislike'
    }
  } catch (err) {
    console.error("❌ 평가 실패:", err)
  }
}

// 세션 삭제
async function deleteSession(id) {
  if (!confirm("이 채팅 세션을 정말 삭제하시겠어요?")) return

  // 👉 현재 활성화된 세션이면 먼저 닫아준다
  if (sessionId.value === id) {
    sessionId.value = null
    messages.value = []
    localStorage.removeItem("chatSessionId")
    console.log("🔒 활성 세션 닫음:", id)
  }

  try {
    // 👉 서버에 삭제 요청 (로그인 상태일 때만)
    if (auth.isLoggedIn) {
      await axios.delete(`https://j13e201.p.ssafy.io/api/v1/chat/sessions/${id}`, {
        headers: {
          Authorization: `Bearer ${auth.accessToken}`,
        },
      })
      console.log("🗑️ 서버 세션 삭제 성공:", id)
    } else {
      console.log("⚠️ 비회원 세션이므로 서버 삭제는 생략:", id)
    }
  } catch (err) {
    console.warn("❌ 서버 세션 삭제 실패, 로컬만 삭제합니다:", err)
  }

  // 👉 로컬 세션 목록에서도 제거 (항상 실행)
  sessions.value = sessions.value.filter(s => s.id !== id)
  localStorage.setItem("chatSessions", JSON.stringify(sessions.value))
  console.log("🗑️ 로컬 세션 삭제 완료:", id)
}

const firstRun = ref(true)
// 초기 실행
onMounted(async () => {
  document.body.style.overflow = 'hidden'
  fetchSessions()

  if (sessionId.value) {
    await loadHistory(sessionId.value)
  }

  // ✅ 쿼리 파라미터는 최초 1회만 처리
  if (route.query.message) {
    const text = route.query.message

    // 👇 send() 전에 미리 쿼리 제거 → 뒤로가기/새로고침시 중복 실행 방지
    router.replace({ path: route.path, query: {} })

    draft.value = text
    if (!sessionId.value) {
      await newChat()
    }
    await send()
  }
})

onUnmounted(() => {
  document.body.style.overflow = ''
})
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
  padding: 16px 12px;
  position: relative;
  z-index: 3;

  display: flex;              /* ✅ flex 컨테이너 */
  flex-direction: column;     /* 위에서 아래로 쌓기 */
  height: calc(100vh - var(--floor-h));  /* ✅ 높이 고정 */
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
  padding: 0 4px;
  overflow-x: auto;
}

/* 태그 + 입력 */
.quick-tags {
  display: flex;
  gap: 10px;
  overflow-x: auto;     /* ⬅ 창이 좁아도 가로 스크롤 */
  white-space: nowrap;  /* ⬅ 줄바꿈 방지 */
  padding-bottom: 4px;
  margin-top: px;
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
  width: 80%;
  padding: 14px 56px 14px 16px;
  border: 1.5px solid #cbb8a2;
  border-radius: 999px;
  background: #fff;
  outline: none;
  color: var(--text);
}

.composer button.send {
  position: absolute;
  right: 230px;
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
.wine-card-wrap {
  position: relative;
  display: inline-block;
}

.cards-row-wrap {
  position: relative; /* 이걸 기준으로 absolute 배치 */
  /* margin-top: 8px; */
}

.cards-row {
  display: flex;
  gap: 18px;
  flex-wrap: wrap;   /* 가로 스크롤 제거 */
  padding: 14px 4px;
  overflow-x: hidden;
}

.actions-global {
  position: absolute;
  right: -100px;     /* 카드 오른쪽 바깥 */
  bottom: 20px;        /* 맨 아래 정렬 */
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 4px;
  opacity: 0;
  transition: opacity 0.2s;
}

/* 카드 hover 또는 버튼 hover 시 유지 */
.cards-row-wrap:hover .actions-global,
.actions-global:hover {
  opacity: 1;
}

.feedback-label {
  font-size: 13px;
  color: #888787;
  text-align: left;   /* 왼쪽 정렬 */
  width: 100%;        /* 줄 전체 쓰게 */
}

.feedback-btns {
  display: flex;
  gap: 0px;
}

.feedback-btns button {
  background: transparent;
  border: none;
  cursor: pointer;
  font-size: 14px;
  opacity: 0.4;
  transition: 0.2s;
}

.feedback-btns button:hover {
  opacity: 0.8;
  transform: scale(1.1);
}

.feedback-btns button.active {
  color: #43413d;
  opacity: 0.9;
}


/* 세션 목록 */
.session-list {
  flex: 1;                /* 남는 공간 다 차지 */
  overflow-y: auto;       /* ✅ 세션 목록만 세로 스크롤 */
  margin-top: 12px;
  padding: 0 0 20px 0;
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

/* 세션 항목 버튼처럼 보이게 */
.session-list li {
  background: #3a2c2c;
  color: #fff;
  padding: 10px 14px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  font-family: 'ONEMobileLight', sans-serif;
  transition: background 0.2s, transform 0.1s;
  display: flex;                 /* ✅ flex 적용 */
  align-items: center;           /* 세로 가운데 정렬 */
  justify-content: space-between;/* 제목 왼쪽 / 아이콘 오른쪽 */
}

.session-list li:hover {
  background: #5a4242;
  transform: translateY(-2px);
}

.session-list li.active {
  background: #f6f6f6;
  color: #3a2c2c;
  font-weight: bold;
}

/* 세션 목록 스크롤바 스타일 */
.session-list::-webkit-scrollbar {
  width: 6px;         /* 얇게 */
}
.session-list::-webkit-scrollbar-track {
  background: transparent; /* 트랙 완전 투명 */
}
.session-list::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.15);  /* 밝은 회색+투명 */
  border-radius: 3px;
}
.session-list::-webkit-scrollbar-thumb:hover {
  background: rgba(255, 255, 255, 0.3);   /* hover 시만 살짝 진하게 */
}

.session-title {
  flex: 1;              /* 남는 공간 다 차지해서 제목 밀착 */
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* 새 채팅 버튼 */
.new-chat-btn {
  position: sticky;
  width: 85px;
  padding: 10px 14px;
  margin-top: 16px;
  border: none;
  border-radius: 8px;
  background: #514040;
  color: #ededed;
  font-size: 14px;
  font-family: 'ONEMobileLight', sans-serif;
  cursor: pointer;
  transition: background 0.2s, transform 0.1s;
  text-align: left;
}

.new-chat-btn:hover {
  background: #836969;
  transform: translateY(-2px);
}

.guest-msg {
  margin-top: 16px;
  padding: 12px;
  color: #fff;
  font-size: 15px;
}
.login-btn {
  display: inline-block;
  margin-top: 8px;
  padding: 8px 12px;
  background: #836969;
  color: #fff;
  border-radius: 6px;
  text-decoration: none;
}
.delete-btn {
  background: transparent;
  border: none;
  color: #ccc;
  cursor: pointer;
  font-size: 14px;
  padding: 4px;
  transition: color 0.2s, transform 0.1s;
}

.delete-btn:hover {
  color: #ff6b6b;
  transform: scale(1.1);
}

.toast {
  position: absolute;
  bottom: 90px; /* 입력창보다 위쪽으로 */
  left: 30%;    /* 화면 가운데보다 살짝 왼쪽 */
  transform: translateX(-50%);
  background: rgba(60, 40, 40, 0.9);
  color: #fff;
  padding: 6px 12px;
  border-radius: 6px;
  font-size: 13px;
  z-index: 500; /* 무조건 위로 */
  animation: fade-in-out 2s forwards;
}

@keyframes fade-in-out {
  0% { opacity: 0; transform: translateY(10px); }
  10% { opacity: 1; transform: translateY(0); }
  90% { opacity: 1; }
  100% { opacity: 0; transform: translateY(10px); }
}
</style>