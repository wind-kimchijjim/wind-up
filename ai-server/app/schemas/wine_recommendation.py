"""
Pydantic Schemas for Wine Recommendation API
"""

from typing import Dict, List, Optional
from pydantic import BaseModel

# ==================== 공통 ====================

class WineSummary(BaseModel):
    """추천 카드에 필요한 간단한 와인 정보"""
    wine_id: int
    name: Optional[str] = None
    type: Optional[str] = None
    price: Optional[int] = None
    rating: Optional[float] = None
    img_url: Optional[str] = None


# ==================== CBF (유사 와인) ====================

class NeighborItem(BaseModel):
    """컨텐츠 기반 필터링으로 얻은 유사 와인"""
    neighbor_wine_id: int
    rank: Optional[int] = None
    final_score: Optional[float] = None
    text_sim: Optional[float] = None
    taste_sim: Optional[float] = None
    summary: Optional[WineSummary] = None     # 카드 요약 정보

class SimilarResponse(BaseModel):
    """CBF 응답"""
    base_wine_id: int
    neighbors: List[NeighborItem]


# ==================== CF (협업 필터링) ====================

class CFRequest(BaseModel):
    """협업 필터링 요청"""
    liked_wine_ids: List[int]
    k: int = 10
    use_mmr: bool = False
    enforce_same_type: bool = False

class CFItem(BaseModel):
    """협업 필터링 추천 결과 항목"""
    wine_id: int
    scores: Dict[str, float]
    summary: Optional[WineSummary] = None

class CFResponse(BaseModel):
    """CF 응답"""
    request_id: str
    pool_size: int
    items: List[CFItem]
