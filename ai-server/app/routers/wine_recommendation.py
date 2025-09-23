"""
FastAPI Router for Wine Recommendation APIs
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
import pickle
from pathlib import Path
import numpy as np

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
    db: Session = Depends(get_db)
):
    """
    컨텐츠 기반 필터링 (CBF)으로 특정 와인의 유사 와인 Top-5 조회
    """
    FIXED_K = 5
    cbf = CBFService(session=db)
    rows = cbf.similar(wine_id, k=FIXED_K)

    items = [
        NeighborItem(
            neighbor_wine_id=r["neighbor_wine_id"],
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
    FIXED_K = 5
    cf = CFService()
    out = cf.recommend(
        liked_wine_ids=payload.liked_wine_ids,
        k=FIXED_K,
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
        ],
        needs_likes=out.get("needs_likes", False),
        message=out.get("message"),
    )

# ==================== Popular Wines (LTR 기반) ====================

@router.get("/popular", response_model=list[WineSummary])
def get_popular_wines(db: Session = Depends(get_db)):
    """
    LightGBM Ranker로 학습된 모델을 활용하여 인기 와인 Top-5 반환
    """
    FIXED_K = 5  # 항상 5개만
    model_path = Path("app/artifacts/ltr/lgbm_ranker.pkl")
    if not model_path.exists():
        sql = text("""
            SELECT w.id, w.name, w.type, w.price, w.expert_rating, w.vintage, w.img_url
            FROM wines w
            ORDER BY w.expert_rating DESC
            LIMIT :limit
        """)
        rows = db.execute(sql, {"limit": FIXED_K}).mappings().all()
        return [
            WineSummary(
                wine_id=r["id"],
                name=r["name"],
                type=r["type"],
                price=r["price"],
                expert_rating=float(r["expert_rating"]) if r["expert_rating"] is not None else None,  # <<< CHANGED
                vintage=r["vintage"],  # <<< CHANGED
                img_url=r["img_url"],
            )
            for r in rows
        ]

    with open(model_path, "rb") as f:
        model = pickle.load(f)

    sql = text("""
        SELECT w.id, w.name, w.type, w.price, w.expert_rating, w.vintage, w.img_url,
               w.expert_rating_count,
               (SELECT COUNT(*) FROM wine_likes wl WHERE wl.wine_id = w.id) AS like_count
        FROM wines w
    """)
    rows = db.execute(sql).mappings().all()

    X, wine_ids, metas = [], [], []
    for r in rows:
        X.append([
            r["expert_rating"] or 0.0,
            r["expert_rating_count"] or 0,
            r["expert_rating"] or 0.0,  # 기존 rating 대신 expert_rating
            r["like_count"] or 0,
        ])
        wine_ids.append(r["id"])
        metas.append(r)

    preds = model.predict(np.array(X))

    ranked = sorted(
        zip(wine_ids, preds, metas),
        key=lambda x: x[1],
        reverse=True
    )[:FIXED_K]

    return [
        WineSummary(
            wine_id=wid,
            name=m["name"],
            type=m["type"],
            price=m["price"],
            expert_rating=float(m["expert_rating"]) if m["expert_rating"] is not None else None,  # <<< CHANGED
            vintage=m["vintage"],  # <<< CHANGED
            img_url=m["img_url"],
        )
        for wid, _, m in ranked
    ]
