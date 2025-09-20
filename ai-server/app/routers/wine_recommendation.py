"""
FastAPI Router for Wine Recommendation APIs
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.recommenders.cbf_service import CBFService
from app.services.recommenders.cf_service import CFService
from app.schemas.wine_recommendation import (
    SimilarResponse, NeighborItem,
    CFRequest, CFResponse, CFItem, WineSummary
)

router = APIRouter(prefix="/wine-recommendations", tags=["wine-recommendations"])

# ==================== CBF (유사 와인) ====================

@router.get("/wines/{wine_id}/similar", response_model=SimilarResponse)
def get_similar_wines(
    wine_id: int,
    k: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """
    컨텐츠 기반 필터링 (CBF)으로 특정 와인의 유사 와인 Top-K 조회
    """
    cbf = CBFService(session=db)
    rows = cbf.similar(wine_id, k=k)

    items = [
        NeighborItem(
            neighbor_wine_id=r["neighbor_wine_id"],
            rank=r.get("rank"),
            final_score=r.get("final_score"),
            text_sim=r.get("text_sim"),
            taste_sim=r.get("taste_sim"),
            summary=WineSummary(**r["summary"]) if r.get("summary") else None
        )
        for r in rows
    ]

    return SimilarResponse(base_wine_id=wine_id, neighbors=items)

# ==================== CF (협업 필터링) ====================

@router.post("/cf", response_model=CFResponse)
def recommend_cf(payload: CFRequest):
    """
    협업 필터링 (ALS) 기반 추천
    - 입력: 사용자가 좋아하는 와인 목록
    - 출력: 유사 와인 Top-K
    """
    cf = CFService()
    out = cf.recommend(
        liked_wine_ids=payload.liked_wine_ids,
        k=payload.k,
        use_mmr=payload.use_mmr,
        enforce_same_type=payload.enforce_same_type,
    )

    return CFResponse(
        request_id=out["request_id"],
        pool_size=out["pool_size"],
        items=[
            CFItem(
                wine_id=it["wine_id"],
                scores=it["scores"],
                summary=WineSummary(**it["summary"]) if it.get("summary") else None
            )
            for it in out["items"]
        ]
    )
