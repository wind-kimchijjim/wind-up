import re

# ---------------------------------------
# 공통: 빈티지(연도) 인식 정규식
# ---------------------------------------
YEAR_RE = re.compile(r"(\d{4})\b")

# ---------------------------------------
# 목록 페이지 (카드) 셀렉터
# ---------------------------------------
# 상세로 이동하는 링크(카드 앵커)
SEL_CARD_LINKS = "a[data-testid='vintagePageLink']"

# 카드 컨테이너: 앵커 기준 상위 div
CARD_CONTAINER_BY_ANCHOR = (
    "xpath=ancestor::div[contains(@class,'card__card') "
    "and contains(@class,'wineCard__wineCardContent')]"
)

# 카드 이미지 (우선: role='img' background-image → fallback: 숨겨진 IMG src)
CARD_IMG_BG = "div[role='img']"
CARD_IMG_FALLBACK = "img[data-testid='deferredHiddenImage']"

# 카드 텍스트 정보
# - 와이너리
CARD_WINERY = ".wineInfoVintage__wineInfoVintage--bXr7s .wineInfoVintage__truncate--3QAtw"

# - 지역/국가 라벨(한 줄)
CARD_REGION_COUNTRY = ".wineInfoLocation__regionAndCountry--1nEJz"

# 평점/리뷰 수
CARD_RATING = ".vivinoRating_averageValue__uDdPM"
CARD_RATING_COUNT = ".vivinoRating_caption__xL84P"

# 가격(장바구니 버튼 안쪽 금액) / 취소선 원가
CARD_PRICE = ".addToCartButton__price--qJdh4"
CARD_PRICE_STRIKE = ".price_strike__mOVjZ"

# 다음 페이지 버튼(목록 페이징)
SEL_NEXT = "div.searchPagination-module__next--1Lpry a"

# ---------------------------------------
# 상세 페이지 (헤드라인/이름 등 최소 셀렉터)
# ---------------------------------------
# 상세 헤드라인/이름
SEL_DETAIL_HEADLINE = ".wineHeadline-module__vintage--1UHSo"
SEL_DETAIL_NAME = (
    ".wineHeadline-module__vintage--1UHSo a.wineHeadline-module__link--G1mKm"
)

# 헤드라인 fallback (빈티지 없는 구조 포함)
HEADLINE_CANDIDATES = [
    SEL_DETAIL_HEADLINE,
    'div[class*="wineHeadline-module__wineHeadline"]',
    "[data-cy='wine-header']",
    "h1[data-cy='wine-header']",
]

# Facts 테이블: 라벨 텍스트로 td를 찾는 동적 XPath
# 예) X_FACT_ROW.format(label="Grapes") / "Alcohol content"
X_FACT_ROW = (
    "xpath=//table[contains(@class,'wineFacts')]/tbody/tr[.//th//*[contains(., '{label}')]]/td"
)

# ---------------------------------------
# 맛/향/페어링
# ---------------------------------------
# Taste (당/산/바디/탄닌 등 게이지 영역)
SEL_TASTE_TABLE = ".tasteStructure__tasteStructure--3YUrG"
SEL_TASTE_ROWS = ".tasteStructure__tasteCharacteristic--jLtsE"
SEL_TASTE_LABEL = ".tasteStructure__property--CLNl_"
SEL_TASTE_INDICATOR = ".indicatorBar__progress--3aXLX"

# 향(인기 키워드 / 언급수 / 그룹명)
# 언급수 문구 컨테이너(예: "41 mentions of <span>black fruit</span> notes")
SEL_SMELL_MENTIONS = 'div[data-testid="mentions"], div[class*="tasteNote__mentions"]'
# 그룹명 span (예: <span class="tasteNote__flavorGroup--...">black fruit</span>)
SEL_SMELL_FLAVOR_GROUP = 'span[class*="tasteNote__flavorGroup"]'

# 페어링(음식)
SEL_PAIRING_CONTAINER = ".foodPairing__foodContainer--1bvxM a"
