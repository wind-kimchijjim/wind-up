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
    const codeRaw   = first(route.query.code)  || ''
    const stateRaw  = first(route.query.state) || ''
    const { back = '/' } = stateRaw ? parseState(stateRaw) : {}

    if (!codeRaw) {
      await router.replace('/login')
      return
    }

    if (isAlreadyTried(codeRaw)) {
      await router.replace('/login')
      return
    }

    if (manual.value) {
      return
    }

    const payload = { code: codeRaw }

    const postRes = await axios.post(`${API_BASE}/auth/google`, payload, {
      withCredentials: true,
      headers: { 'Content-Type': 'application/json' },
      validateStatus: () => true,
      responseType: 'text',
    })

    if (postRes.status >= 400) {
      clearAuthQueryNow()
      await router.replace('/login')
      return
    }

    // 성공: URL 정리
    clearAuthQueryNow()

    // 세션 쿠키 확인
    const meRes = await axios.get(`${API_BASE}/auth/me`, {
      withCredentials: true,
      validateStatus: () => true
    })

    if (meRes.status !== 200) {
      await router.replace('/login')
      return
    }

    const hasProfile = !!meRes?.data?.profileCompleted
    const dest = hasProfile ? (back || '/') : '/profile-setup'
    await router.replace(dest)
  } catch (e) {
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
