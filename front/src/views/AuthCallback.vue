<template>
  <div class="auth-callback">
    <p>{{ manual ? '수동 모드: code만 추출합니다…' : '로그인 처리 중입니다…' }}</p>
  </div>
</template>

<script setup>
import { onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'

const route = useRoute()
const router = useRouter()

/** .env 없어도 동작하도록 fallback */
const API_BASE =
  import.meta.env.VITE_API_BASE ||
  (import.meta.env.DEV ? 'http://localhost:8080/api/v1'
                       : 'https://j13e201.p.ssafy.io/api/v1')

/** utils */
const first = v => (Array.isArray(v) ? v[0] : v)
const safeDecode = v => { try { return decodeURIComponent(v ?? '') } catch { return v ?? '' } }
const parseState = raw => { try { return JSON.parse(atob(raw)) || {} } catch { return {} } }

/** ?manual=1/true 면 교환 안 하고 code만 표시 */
const manual = computed(() => {
  const m = first(route.query.manual)
  return m === '1' || m === 'true'
})

/** 성공/실패 후 URL의 ?code&state 제거 */
function clearAuthQueryNow () {
  try { window.history.replaceState({}, document.title, window.location.pathname) } catch {}
}

/** 동일 code 재제출 방지 */
function isAlreadyTried(code) {
  try {
    const KEY = '__redeemed_oauth_codes__'
    const set = new Set(JSON.parse(sessionStorage.getItem(KEY) || '[]'))
    if (set.has(code)) return true
    set.add(code)
    sessionStorage.setItem(KEY, JSON.stringify([...set]))
    return false
  } catch { return false }
}

/** (선택) PKCE 썼을 가능성 대비: 세션에서 code_verifier 찾아보기 */
function findCodeVerifier(){
  try {
    const candidates = ['pkce_verifier','code_verifier','g_pkce_verifier']
    for (const k of candidates) {
      const v = sessionStorage.getItem(k)
      if (v) return v
    }
  } catch {}
  return ''
}

let sent = false

onMounted(async () => {
  if (sent) return
  sent = true

  try {
    console.log('[OAuth] MOUNTED')
    console.log('[OAuth] route.fullPath =', route.fullPath)
    console.log('[OAuth] route.query   =', route.query)

    const codeRaw   = first(route.query.code)  || ''
    const stateRaw  = first(route.query.state) || ''
    const { back = '/' } = stateRaw ? parseState(stateRaw) : {}

    const codeDecoded = safeDecode(codeRaw)
    console.log('[OAuth] raw code     =', codeRaw)
    console.log('[OAuth] decoded code =', codeDecoded)
    console.log('[OAuth] manual mode? =', manual.value)
    console.log('[OAuth] state.back   =', back)

    if (!codeRaw) {
      console.warn('[OAuth] code 없음 → /login')
      await router.replace('/login')
      return
    }

    if (isAlreadyTried(codeRaw)) {
      console.warn('[OAuth] 동일 code 재시도 감지 → /login')
      await router.replace('/login')
      return
    }

    if (manual.value) {
      console.info('[OAuth][MANUAL] Use this code in Postman:', codeRaw)
      return
    }

    const redirectUri = `${window.location.origin}/auth/callback`
    const code_verifier = findCodeVerifier()

    // 서버 네이밍 차이 대비: redirectUri & redirect_uri 모두 보냄
    const payload = {
      code: codeRaw,
      // redirectUri,
      // redirect_uri: redirectUri,
      // ...(code_verifier ? { code_verifier } : {})
    }
    console.log('[OAuth] POST /auth/google payload =', payload)

    const postRes = await axios.post(`${API_BASE}/auth/google`, payload, {
      withCredentials: true,
      headers: { 'Content-Type': 'application/json' },
      validateStatus: () => true,
      responseType: 'text',
    })
    console.log('[OAuth] POST /auth/google =>', postRes.status, postRes.data)

    if (postRes.status >= 400) {
      console.error('[OAuth] 교환 실패:', postRes.status, postRes.data)
      // 실패해도 코드가 URL에 남아있으면 혼동 → 제거
      clearAuthQueryNow()
      await router.replace('/login')
      return
    }

    // 성공: URL 정리
    clearAuthQueryNow()

    // 세션 쿠키 확인
    // const meRes = await axios.get(`${API_BASE}/auth/me`, {
    //   withCredentials: true,
    //   validateStatus: () => true
    // })
    // console.log('[OAuth] GET /auth/me =>', meRes.status, meRes.data)

    // if (meRes.status !== 200) {
    //   console.error('[OAuth] me 조회 실패:', meRes.status, meRes.data)
    //   await router.replace('/login')
    //   return
    // }

    // const hasProfile = !!meRes?.data?.profileCompleted
    // const dest = hasProfile ? (back || '/') : '/profile-setup'
    const dest = '/'; 
    console.log('[OAuth] navigate to →', dest)
    await router.replace(dest)
  } catch (e) {
    console.error('[OAuth] 예외:', e?.response?.status, e?.response?.data || e)
    await router.replace('/login')
  }
})
</script>

<style scoped>
.auth-callback{
  display:flex; align-items:center; justify-content:center;
  min-height:60vh; font-size:1.1rem; color:#555;
}
</style>
