// src/stores/auth.js
import { defineStore } from 'pinia'
import axios from 'axios'
const KEY = 'windup_auth_v1'

function load() {
  try {
    return JSON.parse(localStorage.getItem(KEY)) || null
  } catch {
    return null
  }
}
function save(state) {
  localStorage.setItem(
    KEY,
    JSON.stringify({
      accessToken: state.accessToken,
      user: state.user,
      profileCompleted: state.profileCompleted,
    }),
  )
}
// 개발용: 구글 ID 토큰 디코드(검증 X)
function decodeJwt(token) {
  try {
    const payload = token.split('.')[1]
    const json = atob(payload.replace(/-/g, '+').replace(/_/g, '/'))
    return JSON.parse(decodeURIComponent(escape(json)))
  } catch {
    return {}
  }
}

export const useAuthStore = defineStore('auth', {
  state: () => ({
    accessToken: null,
    user: null, // { id, email, name, picture, nickname, avatar }
    profileCompleted: false,
  }),
  getters: {
    isLoggedIn: (s) => !!s.accessToken, // 토큰 있으면 로그인으로 간주
    authHeader: (s) => (s.accessToken ? `Bearer ${s.accessToken}` : ''),
  },
  actions: {
    hydrate() {
      const data = load()
      if (data) {
        this.accessToken = data.accessToken
        this.user = data.user
        this.profileCompleted = !!data.profileCompleted
      }
      // ★ 새로고침 복원 시 axios 헤더 연결
      if (this.accessToken) {
        axios.defaults.headers.common['Authorization'] = `Bearer ${this.accessToken}`
      } else {
        delete axios.defaults.headers.common['Authorization']
      }
    },

    // ★ 서버(OAuth 교환)에서 받은 accessToken 저장용 (공용)
    setAccessToken(token) {
      this.accessToken = token || null
      if (token) {
        axios.defaults.headers.common['Authorization'] = `Bearer ${token}`
      } else {
        delete axios.defaults.headers.common['Authorization']
      }
      save(this)
    },
    // A) 구글 버튼으로 로그인(프론트 디코드, 개발용)
    loginWithGoogleIdToken(idToken) {
      const claims = decodeJwt(idToken) || {}
      this.accessToken = idToken
      this.user = {
        id: claims.sub || crypto.randomUUID(),
        email: claims.email || 'guest@example.com',
        name: claims.name || 'Guest',
        picture: claims.picture || '/assets/avatars/ham1.png',
        nickname: this.user?.nickname,
        avatar: this.user?.avatar,
      }
      this.profileCompleted = !!(this.user.nickname && this.user.avatar)
      save(this)
      axios.defaults.headers.common['Authorization'] = `Bearer ${idToken}`
    },
    // B) 개발용 게스트 로그인
    devLogin() {
      this.accessToken = 'dev-' + Math.random().toString(36).slice(2)
      this.user = {
        id: crypto.randomUUID(),
        email: 'guest@windup.local',
        name: 'WindUp Guest',
        picture: '/assets/avatars/ham2.png',
      }
      this.profileCompleted = false
      save(this)
      axios.defaults.headers.common['Authorization'] = `Bearer ${this.accessToken}`
    },
    saveProfile({ nickname, avatar }) {
      if (!this.user) throw new Error('Not logged in')
      this.user.nickname = nickname
      this.user.avatar = avatar
      this.profileCompleted = true
      save(this)
    },
    logout() {
      this.accessToken = null
      this.user = null
      this.profileCompleted = false
      localStorage.removeItem(KEY)
      delete axios.defaults.headers.common['Authorization']
      // 선택: OAuth 중복제출 방지 키도 정리하고 싶으면
      // sessionStorage.removeItem('__redeemed_oauth_codes__')
    },
  },
})
