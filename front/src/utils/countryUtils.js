// 한국어 국가명을 영어 파일명으로 매칭하는 유틸 함수
export function getCountryImageName(countryText) {
  if (!countryText) return null;
  
  // "프랑스(France)" 형태에서 한국어 부분만 추출
  const koreanName = countryText.split('(')[0].trim();
  
  // 한국어 -> 영어 매칭 맵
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
    '뉴질랜드': 'New Zealand',
    '남아프리카공화국': 'South Africa',
    '남아프리카': 'South Africa',
    '오스트리아': 'Austria',
    '헝가리': 'Hungary',
    '그리스': 'Greece',
    '불가리아': 'Bulgaria',
    '루마니아': 'Romania',
    '크로아티아': 'Croatia',
    '슬로베니아': 'Slovenia',
    '슬로바키아': 'Slovakia',
    '체코': 'Czech Republic',
    '몰도바': 'Moldova',
    '우크라이나': 'Ukraine',
    '조지아': 'Georgia',
    '아르메니아': 'Armenia',
    '터키': 'Turkey',
    '레바논': 'Lebanon',
    '이스라엘': 'Israel',
    '모로코': 'Morocco',
    '인도': 'India',
    '중국': 'China',
    '일본': 'Japan',
    '캐나다': 'Canada',
    '브라질': 'Brazil',
    '우루과이': 'Uruguay',
    '페루': 'Peru',
    '멕시코': 'Mexico',
    '스위스': 'Switzerland',
    '영국': 'United Kingdom',
    '키프로스': 'Cyprus'
  };
  
  return countryMap[koreanName] || null;
}

// 국가 이미지 경로를 반환하는 함수
export function getCountryImagePath(countryText) {
  if (!countryText) return null;
  
  // 한국어 국가명인 경우 영어로 변환
  let englishName = getCountryImageName(countryText);
  
  // 이미 영어인 경우 직접 사용 (API에서 영어로 올 가능성)
  if (!englishName) {
    englishName = countryText.trim();
  }
  
  // USA -> United States 매핑
  if (englishName === 'USA') {
    englishName = 'United States';
  }
  
  // 가능한 이미지 파일명들
  const possibleNames = [
    englishName,
    englishName.replace(/\s+/g, ''), // 공백 제거
    englishName.replace(/\s+/g, '_'), // 공백을 언더스코어로
    englishName.replace(/\s+/g, '-'), // 공백을 하이픈으로
  ];
  
  // 각각의 가능한 파일명으로 시도
  for (const name of possibleNames) {
    try {
      return new URL(`../assets/Country/${name}.png`, import.meta.url).href;
    } catch (error) {
      // 다음 이름으로 시도
      continue;
    }
  }
  
  console.warn(`Country image not found for: ${countryText} (tried: ${possibleNames.join(', ')})`);
  return null;
}