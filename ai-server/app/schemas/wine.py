"""
Pydantic Schemas for Wine API
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from decimal import Decimal

# ==================== Base Schemas ====================

class TasteProfileBase(BaseModel):
    """맛 프로필 기본 스키마"""
    light_bold: int
    dry_sweet: int
    soft_acidic: int
    smooth_tannic: int
    gentle_fizzy: int

class TasteProfile(TasteProfileBase):
    """맛 프로필 응답 스키마"""
    wine_id: int
    
    class Config:
        from_attributes = True

class WineNoteBase(BaseModel):
    """와인 노트 기본 스키마"""
    aroma: Optional[str] = None

class WineNote(WineNoteBase):
    """와인 노트 응답 스키마"""
    id: int
    wine_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class GrapeVarietyBase(BaseModel):
    """포도 품종 기본 스키마"""
    name: str

class GrapeVariety(GrapeVarietyBase):
    """포도 품종 응답 스키마"""
    id: int
    
    class Config:
        from_attributes = True

class WineGrapeVariety(BaseModel):
    """와인-포도품종 관계 스키마"""
    grape_variety: GrapeVariety
    percent: int
    
    class Config:
        from_attributes = True

class FoodBase(BaseModel):
    """음식 기본 스키마"""
    name: str

class Food(FoodBase):
    """음식 응답 스키마"""
    id: int
    
    class Config:
        from_attributes = True

class PairingBase(BaseModel):
    """페어링 기본 스키마"""
    food: Food
    
    class Config:
        from_attributes = True

# ==================== Wine Schemas ====================

class WineBase(BaseModel):
    """와인 기본 스키마"""
    name: str
    vintage: Optional[int] = None
    country: str
    region: str
    winery: str
    price: Decimal = Field(..., max_digits=10, decimal_places=2, description="가격 (원)")
    img_url: Optional[str] = None
    rating: Decimal = Field(..., max_digits=3, decimal_places=2, ge=0, le=5, description="평점 (0-5)")
    rating_count: Optional[int] = None
    type: str
    description: Optional[str] = None
    abv: Optional[Decimal] = Field(None, max_digits=4, decimal_places=2, ge=0, le=100, description="알코올 도수 (%)")
    expert_rating: Optional[Decimal] = Field(None, max_digits=3, decimal_places=1, ge=0, le=5, description="전문가 평점")

class WineCreate(WineBase):
    """와인 생성 스키마"""
    taste_profile: TasteProfileBase
    wine_notes: List[WineNoteBase] = []
    grape_varieties: List[str] = []
    food_pairings: List[str] = []

class WineUpdate(BaseModel):
    """와인 업데이트 스키마"""
    name: Optional[str] = None
    vintage: Optional[int] = None
    country: Optional[str] = None
    region: Optional[str] = None
    winery: Optional[str] = None
    price: Optional[Decimal] = Field(None, max_digits=10, decimal_places=2)
    img_url: Optional[str] = None
    rating: Optional[Decimal] = Field(None, max_digits=3, decimal_places=2, ge=0, le=5)
    rating_count: Optional[int] = None
    type: Optional[str] = None
    description: Optional[str] = None
    abv: Optional[Decimal] = Field(None, max_digits=4, decimal_places=2, ge=0, le=100)
    expert_rating: Optional[Decimal] = Field(None, max_digits=3, decimal_places=1, ge=0, le=5)

class WineList(WineBase):
    """와인 목록 조회용 스키마 (간단한 정보만)"""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class WineDetail(WineBase):
    """와인 상세 조회용 스키마 (모든 관계 데이터 포함)"""
    id: int
    created_at: datetime
    updated_at: datetime
    taste_profile: Optional[TasteProfile] = None
    wine_notes: List[WineNote] = []
    grape_varieties: List[WineGrapeVariety] = []
    pairings: List[PairingBase] = []
    
    class Config:
        from_attributes = True

class WineSimple(BaseModel):
    """간단한 와인 정보 (검색 결과용)"""
    id: int
    name: str
    winery: str
    country: str
    region: str
    type: str
    price: Decimal
    rating: Decimal
    vintage: Optional[int] = None
    img_url: Optional[str] = None
    
    class Config:
        from_attributes = True

# ==================== Query Schemas ====================

class WineSearchParams(BaseModel):
    """와인 검색 파라미터"""
    q: Optional[str] = None              # 키워드 검색
    country: Optional[str] = None        # 국가
    region: Optional[str] = None         # 지역
    winery: Optional[str] = None         # 와이너리
    wine_type: Optional[str] = None      # 와인 타입
    min_price: Optional[float] = None    # 최소 가격
    max_price: Optional[float] = None    # 최대 가격
    min_rating: Optional[float] = None   # 최소 평점
    vintage: Optional[int] = None        # 빈티지
    grape_variety: Optional[str] = None  # 포도 품종
    food_pairing: Optional[str] = None   # 음식 페어링
    skip: int = 0                        # 페이징 오프셋
    limit: int = 100                     # 페이징 리미트

class WineSortParams(BaseModel):
    """와인 정렬 파라미터"""
    sort_by: str = "id"  # id, name, price, rating, created_at
    order: str = "asc"   # asc, desc

# ==================== Response Schemas ====================

class WineImportStats(BaseModel):
    """데이터 가져오기 통계"""
    wines: int
    taste_profiles: int
    grape_varieties: int
    foods: int
    wine_notes: int
    pairings: int
    by_type: List[Dict[str, Any]]

class WineImportResult(BaseModel):
    """데이터 가져오기 결과"""
    total: int
    imported: int
    errors: int
    message: str

class PaginatedWineResponse(BaseModel):
    """페이징된 와인 목록 응답"""
    items: List[WineList]
    total: int
    skip: int
    limit: int
    has_next: bool
    has_prev: bool

class APIResponse(BaseModel):
    """표준 API 응답"""
    success: bool
    message: str
    data: Optional[Any] = None
    error: Optional[str] = None

# ==================== Statistics Schemas ====================

class WineTypeStats(BaseModel):
    """와인 타입별 통계"""
    type: str
    count: int
    avg_price: float
    avg_rating: float
    min_price: float
    max_price: float

class CountryStats(BaseModel):
    """국가별 통계"""
    country: str
    count: int
    avg_price: float
    avg_rating: float

class WineStats(BaseModel):
    """전체 와인 통계"""
    total_wines: int
    total_wineries: int
    total_countries: int
    total_regions: int
    avg_price: float
    avg_rating: float
    price_range: Dict[str, float]
    rating_distribution: Dict[str, int]
    by_type: List[WineTypeStats]
    by_country: List[CountryStats]