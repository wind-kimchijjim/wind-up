<!-- <template>
  <div class="auth-callback">
    <p>
      {{ manual ? '수동 모드: code만 추출합니다…' : '로그인 처리 중입니다…' }}
    </p>
  </div>
</template>

<script setup>
import { onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'

const route = useRoute()
const router = useRouter()

// helpers
const first = v => Array.isArray(v) ? v[0] : v
const safeDecode = v => { try { return decodeURIComponent(v ?? '') } catch { return v ?? '' } }
const parseState = raw => { try { return JSON.parse(atob(raw)) || {} } catch { return {} } }

// 쿼리 ?manual=1 또는 true 이면 수동 모드 (프론트에서 교환 안 함)
const manual = computed(() => {
  const m = first(route.query.manual)
  return m === '1' || m === 'true'
})

let sent = false // 중복 호출 가드

onMounted(async () => {
  if (sent) return
  sent = true

  console.log('[OAuth] MOUNTED')
  console.log('[OAuth] route.fullPath =', route.fullPath)
  console.log('[OAuth] route.query   =', route.query)

  // 1) code/state 추출 + 디코딩
  const rawCode  = first(route.query.code)
  const rawState = first(route.query.state)
  // const code = safeDecode(rawCode)
  const { back = '/' } = rawState ? parseState(rawState) : {}

  // ★ 여기서 code를 "온전하게" 콘솔에 찍습니다
  console.log('[OAuth] raw code     =', rawCode)
  // console.log('[OAuth] decoded code =', code)
  console.log('[OAuth] manual mode? =', manual.value)
  console.log('[OAuth] state.back   =', back)


  if (!rawCode) {
    console.warn('[OAuth] code 없음 → /login')
    router.replace('/login')
    return
  }

  // 수동 모드: 프론트는 교환하지 않고 code만 출력 후 종료 (Postman 등으로만 교환)
  if (manual.value) {
    console.info('[OAuth][MANUAL] Use this code in Postman:', rawCode)
    // 필요시: window.__lastOAuthCode = code
    return
  }

  try {
    // 3) 백엔드에 code 교환 요청 (실패여도 본문 보이게)
    console.log('[OAuth] POST /auth/google payload =', { rawCode }) // 전체 코드 출력
    const postRes = await axios.post(
      `${import.meta.env.VITE_API_BASE}/auth/google`,
      { code: rawCode }, // JSON
      {
        withCredentials: true,
        headers: { 'Content-Type': 'application/json' },
        validateStatus: () => true,   // ❗ 4xx/5xx도 throw 안 하고 본문 확인
        responseType: 'text',         // ❗ 문자열/JSON 모두 수용
      }
    )
    console.log('[OAuth] POST /auth/google =>', postRes.status, postRes.data)

    if (postRes.status >= 400) {
      console.error('[OAuth] 교환 실패:', postRes.status, postRes.data)
      router.replace('/login')
      return
    }
    // ✅ 성공 후 즉시 URL에서 code/state/manual 제거
     window.history.replaceState({}, document.title, window.location.pathname)
    // 4) 쿠키 세팅 확인 → /auth/me
    const meRes = await axios.get(
      `${import.meta.env.VITE_API_BASE}/auth/me`,
      { withCredentials: true, validateStatus: () => true }
    )
    console.log('[OAuth] GET /auth/me =>', meRes.status, meRes.data)

    if (meRes.status !== 200) {
      console.error('[OAuth] me 조회 실패:', meRes.status, meRes.data)
      router.replace('/login')
      return
    }

    // 5) 분기
    const hasProfile = !!meRes?.data?.profileCompleted
    const dest = hasProfile ? (back || '/') : '/profile-setup'
    console.log('[OAuth] navigate to →', dest)
    router.replace(dest)
  } catch (e) {
    console.error('[OAuth] 예외:', e?.response?.status, e?.response?.data || e)
    router.replace('/login')
  }
})
</script>

<style scoped>
.auth-callback{

  display:flex; align-items:center; justify-content:center;
  min-height:60vh; font-size:1.1rem; color:#555;
}
</style> -->
