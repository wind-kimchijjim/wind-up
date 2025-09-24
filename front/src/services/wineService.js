import axios from 'axios'

const API_BASE_URL = ''  // Vite의 프록시를 사용하므로 기본 URL은 비워둡니다

// 와인 목록 조회 API
export const getWineList = async (filters = {}, page = 1, size = 10, sort = 'ratingDesc') => {
  try {
    const params = new URLSearchParams()
    params.append('page', page - 1) // API는 0부터 시작
    params.append('size', size)
    params.append('sort', sort)

    const token = localStorage.getItem('accessToken')
    const headers = {}
    if (token) {
      headers.Authorization = `Bearer ${token}`
    }

    const response = await axios.post(`${API_BASE_URL}/api/v1/wines?${params}`, filters, {
      headers: {
        'Content-Type': 'application/json',
        ...headers
      }
    })

    return response.data
  } catch (error) {
    console.error('와인 목록 조회 실패:', error)
    throw error
  }
}

// 인기 와인 목록 조회 API
export const getPopularWines = async () => {
  try {
    const response = await axios.get(`${API_BASE_URL}/api/v1/wines/popular`)
    if (Array.isArray(response.data)) {
      return response.data
    } else if (response.data && Array.isArray(response.data.result?.wines)) {
      return response.data.result.wines
    } else {
      console.error('예상치 못한 응답 형식:', response.data)
      return []
    }
  } catch (error) {
    console.error('인기 와인 목록 조회 실패:', error)
    throw error
  }
}

// 프론트엔드 타입을 API 타입으로 매핑
export const mapTypeToAPI = (koreanType) => {
  const typeMap = {
    '레드': 'Red',
    '화이트': 'White',
    '로제': 'Rosé',
    '스파클링': 'Sparkling',
    '디저트': 'Dessert',
    '주정강화': 'Fortified'
  }
  return typeMap[koreanType] || koreanType
}

// 프론트엔드 국가명을 API 국가명으로 매핑
export const mapCountryToAPI = (koreanCountry) => {
  const countryMap = {
    '프랑스': 'France',
    '이탈리아': 'Italy',
    '미국': 'United States',
    '스페인': 'Spain',
    '독일': 'Germany',
    '포르투갈': 'Portugal',
    '호주': 'Australia',
    '칠레': 'Chile',
    '아르헨티나': 'Argentina',
    '남아프리카공화국': 'South Africa',
    '뉴질랜드': 'New Zealand',
    '오스트리아': 'Austria',
    '그리스': 'Greece',
    '헝가리': 'Hungary',
    '레바논': 'Lebanon',
    '크로아티아': 'Croatia'
  }
  return countryMap[koreanCountry] || koreanCountry
}

// 맛 선택 배열을 API 값으로 변환 (1~5단계를 20, 40, 60, 80, 100으로)
export const mapTasteToAPI = (tasteArray) => {
  const activeIndex = tasteArray.findIndex((value, index) => {
    // 현재 인덱스까지는 true이고, 다음 인덱스부터는 false인지 확인
    return value && (index === tasteArray.length - 1 || !tasteArray[index + 1])
  })
  
  if (activeIndex === -1) return null
  return (activeIndex + 1) * 20 // 1단계=20, 2단계=40, 3단계=60, 4단계=80, 5단계=100
}

// API 타입을 프론트엔드 타입으로 매핑
export const mapTypeFromAPI = (apiType) => {
  const typeMap = {
    'Red': '레드',
    'White': '화이트',
    'Rosé': '로제',
    'Sparkling': '스파클링',
    'Dessert': '디저트',
    'Fortified': '주정강화'
  }
  return typeMap[apiType] || apiType
}

// API 국가명을 한국어로 매핑
export const mapCountryFromAPI = (apiCountry) => {
  const countryMap = {
    'France': '프랑스',
    'Italy': '이탈리아',
    'United States': '미국',
    'USA': '미국',
    'Spain': '스페인',
    'Germany': '독일',
    'Portugal': '포르투갈',
    'Australia': '호주',
    'Chile': '칠레',
    'Argentina': '아르헨티나',
    'South Africa': '남아프리카공화국',
    'New Zealand': '뉴질랜드',
    'Austria': '오스트리아',
    'Hungary': '헝가리',
    'Greece': '그리스',
    'Bulgaria': '불가리아',
    'Romania': '루마니아',
    'Croatia': '크로아티아',
    'Slovenia': '슬로베니아',
    'Slovakia': '슬로바키아',
    'Czech Republic': '체코',
    'Moldova': '몰도바',
    'Ukraine': '우크라이나',
    'Georgia': '조지아',
    'Armenia': '아르메니아',
    'Turkey': '터키',
    'Lebanon': '레바논',
    'Israel': '이스라엘',
    'Morocco': '모로코',
    'India': '인도',
    'Canada': '캐나다',
    'Brazil': '브라질',
    'Uruguay': '우루과이',
    'Peru': '페루',
    'Mexico': '멕시코',
    'Switzerland': '스위스',
    'United Kingdom': '영국',
    'Cyprus': '키프로스'
  }
  return countryMap[apiCountry] || apiCountry
}

// 주요 10개 국가 목록 (기타나라 필터에서 제외할 국가들)
export const getMainCountries = () => {
  return [
    'France', 'Italy', 'Chile', 'Argentina', 'United States', 'USA', 'US',
    'Australia', 'New Zealand', 'Spain', 'Germany', 'Portugal'
  ]
}

// 기타 국가들 목록 (주요 10개국 제외) - 실제 와인 생산국 중심
export const getOtherCountries = () => {
  return [
    // 유럽 기타 국가
    'Austria', 'Hungary', 'Greece', 'Bulgaria', 'Romania', 'Croatia',
    'Slovenia', 'Slovakia', 'Czech Republic', 'Moldova', 'Ukraine',
    'Georgia', 'Armenia', 'Turkey', 'Switzerland', 'United Kingdom',
    'Cyprus', 'Luxembourg', 'Belgium', 'Netherlands', 'Denmark',
    
    // 중동/북아프리카
    'Lebanon', 'Israel', 'Morocco', 'Tunisia', 'Algeria', 'Egypt',
    
    // 아시아
    'India', 'China', 'Japan', 'South Korea', 'Korea', 'Thailand',
    'Myanmar', 'Vietnam', 
    
    // 아메리카 기타
    'Canada', 'Brazil', 'Uruguay', 'Peru', 'Mexico', 'Bolivia',
    'Colombia', 'Venezuela', 'Ecuador',
    
    // 아프리카 기타  
    'Zimbabwe', 'Namibia', 'Kenya', 'Ethiopia', 'Tanzania', 'Madagascar'
  ]
}