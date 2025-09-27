import axios from 'axios'

const API_BASE_URL = '' // Vite의 프록시를 사용하므로 기본 URL은 비워둡니다

// 와인 좋아요 추가
export const likeWine = async (wineId) => {
  try {
    const token = localStorage.getItem('accessToken')
    if (!token) {
      throw new Error('로그인이 필요합니다.')
    }

    const response = await axios.post(
      `${API_BASE_URL}/api/v1/wines/${wineId}/likes`,
      {},
      {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      },
    )

    return response.data
  } catch (error) {
    console.error('와인 좋아요 실패:', error)
    throw error
  }
}

// 와인 좋아요 해제
export const unlikeWine = async (wineId) => {
  try {
    const token = localStorage.getItem('accessToken')
    if (!token) {
      throw new Error('로그인이 필요합니다.')
    }

    const response = await axios.delete(`${API_BASE_URL}/api/v1/wines/${wineId}/likes`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    })

    return response.data
  } catch (error) {
    console.error('와인 좋아요 해제 실패:', error)
    throw error
  }
}

// 좋아요한 와인 목록 조회
export const getLikedWines = async () => {
  try {
    const token = localStorage.getItem('accessToken')
    if (!token) {
      throw new Error('로그인이 필요합니다.')
    }

    const response = await axios.get(`${API_BASE_URL}/api/v1/users/me/wines/likes`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    })

    return response.data
  } catch (error) {
    console.error('좋아요한 와인 목록 조회 실패:', error)
    throw error
  }
}
