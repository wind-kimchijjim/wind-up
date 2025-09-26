<template>
  <div class="auth-callback">
    <p>{{ manual ? '수동 모드: code만 추출합니다…' : '로그인 처리 중입니다…' }}</p>
  </div>
</template>

<script setup>
import { onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'
import { useAuthStore } from '@/stores/auth'  

const auth = useAuthStore()   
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

/** (선택) PKCE 썼을 가능성 대비 */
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

/** JWT exp(초) → ms */
function jwtExpMs(token) {
  try {
    const parts = (token || '').split('.')
    if (parts.length < 2) return null
    const payload = JSON.parse(atob(parts[1]))
    return payload?.exp ? payload.exp * 1000 : null
  } catch {}
  return null
}

/** 응답 바디에서 토큰 추출 (이번 서버는 바디 루트에 넣어줌) */
function extractTokensFromBody(res) {
  let body = res?.data
  if (typeof body === 'string') { try { body = JSON.parse(body) } catch {} }
  return {
    accessToken:  body?.accessToken  || '',
    refreshToken: body?.refreshToken || '',
    tokenType:    body?.tokenType    || 'Bearer',
    expiresIn:    body?.expiresIn    ?? null,
  }
}

/** 저장 + axios Authorization 세팅 */
function saveAndWireTokens({ accessToken, refreshToken, tokenType = 'Bearer', expiresIn }) {
  if (!accessToken) return false
  try {
    localStorage.setItem('accessToken', accessToken)
    if (refreshToken) localStorage.setItem('refreshToken', refreshToken)
    localStorage.setItem('tokenType', tokenType)

    const expMs = Number.isFinite(Number(expiresIn))
      ? Date.now() + Number(expiresIn) * 1000
      : jwtExpMs(accessToken)
    if (expMs) localStorage.setItem('accessTokenExpiresAt', String(expMs))

    axios.defaults.headers.common['Authorization'] = `${tokenType} ${accessToken}`
    return true
  } catch {
    return false
  }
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

    // 서버 네이밍 차이 대비: 필요하면 아래 주석 해제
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
    console.log('[OAuth] POST /auth/google => status =', postRes.status)

    if (postRes.status >= 400) {
      console.error('[OAuth] 교환 실패:', postRes.status, postRes.data)
      clearAuthQueryNow()
      await router.replace('/login')
      return
    }

    // ★ 토큰 저장
   const tokens = extractTokensFromBody(postRes)
   console.log('[DEBUG] extracted tokens =', tokens)
   auth.setAccessToken(tokens.accessToken)
   const ok = !!auth.accessToken

    console.log('[DBG] accessToken =', localStorage.getItem('accessToken'))
    console.log('[DBG] tokenType   =', localStorage.getItem('tokenType'))
    console.log('[DBG] expiresAt   =', localStorage.getItem('accessTokenExpiresAt'))

    // meRes.status가 200이 아니어도 accessToken이 있으면 메인으로 보냄
    if (meRes.status !== 200) {
      if (auth.accessToken) {
        await router.replace('/')
        return
      } else {
        await router.replace('/login')
        return
      }
    }

    // URL 정리
    clearAuthQueryNow()

    // 목적지: back이 /login이면 무시하고 홈으로
    const dest = (back && back !== '/login') ? back : '/'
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
