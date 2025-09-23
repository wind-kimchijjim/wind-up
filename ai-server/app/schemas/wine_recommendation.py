"""
Pydantic Schemas for Wine Recommendation API
"""

from typing import Dict, List, Optional
from pydantic import BaseModel, Field

# ==================== 공통 ====================

class WineSummary(BaseModel):
    """추천 카드에 필요한 간단한 와인 정보"""
    wine_id: int
    name: Optional[str] = None
    type: Optional[str] = None
    price: Optional[int] = None
    expert_rating: Optional[float] = None   # <<< CHANGED (rating → expert_rating)
    vintage: Optional[int] = None           # <<< ADDED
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
    """
    CF 응답
    - needs_likes: 좋아요(관심 와인)가 0개인 경우 True로 내려 프론트가 안내 문구를 표시할 수 있게 함
    - message: 안내 문구(예: '관심 와인을 등록해주세요')
    """
    request_id: str
    pool_size: int
    items: List[CFItem]
    needs_likes: bool = Field(default=False, description="좋아요(관심 와인)가 필요하면 True")
    message: Optional[str] = Field(default=None, description="안내 메시지")


# ==================== LTR (학습 기반 랭킹: LightGBM Ranker 등) ====================

class LTRRequest(BaseModel):
    """LTR 추천 요청"""
    k: int = 5

class LTRItem(BaseModel):
    """LTR 추천 결과 항목"""
    wine_id: int
    score: float
    summary: Optional[WineSummary] = None

class LTRResponse(BaseModel):
    """LTR 응답"""
    request_id: str
    items: List[LTRItem]
