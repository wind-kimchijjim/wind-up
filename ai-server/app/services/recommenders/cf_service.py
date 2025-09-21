"""
Collaborative Filtering Service
- Primary: ALS (Alternating Least Squares) item-factors
- Fallback: co-like 기반(다른 유저가 함께 좋아한 와인) 협업 신호
"""

import os
import pickle
import uuid
from typing import List, Dict, Any, Optional
from pathlib import Path
import numpy as np
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db_context


class CFService:
    def __init__(self):
        self.model = None
        self.wine_id_to_index: Dict[int, int] = {}
        self.index_to_wine_id: Dict[int, int] = {}
        self.model_path = Path(__file__).parent.parent.parent / "artifacts" / "cf_als"

    # ---------------------------
    # ALS 로드
    # ---------------------------
    def _load_model(self):
        """ALS 모델과 매핑 정보 로드"""
        if self.model is not None:
            return

        model_file = self.model_path / "als_model.pkl"
        mapping_file = self.model_path / "wine_mapping.pkl"

        if not model_file.exists() or not mapping_file.exists():
            # 모델이 아직 없으면 폴백으로 처리
            raise FileNotFoundError("ALS 모델 파일이 없습니다. 폴백(co-like)으로 진행합니다.")

        with open(model_file, "rb") as f:
            self.model = pickle.load(f)

        with open(mapping_file, "rb") as f:
            mapping_data = pickle.load(f)
            self.wine_id_to_index = mapping_data["wine_id_to_index"]
            self.index_to_wine_id = mapping_data["index_to_wine_id"]

    # ---------------------------
    # 요약 정보
    # ---------------------------
    def _get_wine_summary_by_session(self, db: Session, wine_id: int) -> Optional[Dict[str, Any]]:
        row = db.execute(
            text(
                """
                SELECT id, name, type, price, rating, img_url
                FROM wines
                WHERE id = :wine_id
                """
            ),
            {"wine_id": wine_id},
        ).fetchone()

        if not row:
            return None
        m = row._mapping
        return {
            "wine_id": int(m["id"]),
            "name": m["name"],
            "type": m["type"],
            "price": m["price"],
            "rating": float(m["rating"]) if m["rating"] is not None else None,
            "img_url": m["img_url"],
        }

    def _get_wine_summary(self, wine_id: int) -> Optional[Dict[str, Any]]:
        with get_db_context() as db:
            return self._get_wine_summary_by_session(db, wine_id)

    # ---------------------------
    # Fallback: co-like 기반 추천
    # ---------------------------
    def _fallback_colike(
        self,
        liked_wine_ids: List[int],
        k: int,
        enforce_same_type: bool = False,
    ) -> List[Dict[str, Any]]:
        """
        나와 같은 와인을 좋아한 사용자들이 함께 좋아한 다른 와인을 집계해서 추천
        - 매우 가벼운 협업신호(ALS 없이 동작)
        - 점수: co_like_users / sqrt(pop_base * pop_cand) (PMI 유사 정규화) 단순화 버전
        """
        if not liked_wine_ids:
            return []

        with get_db_context() as db:
            # 후보 집계: 내가 좋아한 와인을 좋아한 유저들이 좋아한 '다른' 와인
            # co_like_users, cand_pop, base_pop(평균 대용)을 구해 간단 정규화 점수 계산
            sql = text(
                """
                WITH base_likers AS (
                    SELECT DISTINCT user_id
                    FROM wine_likes
                    WHERE wine_id IN :liked
                ),
                cand AS (
                    SELECT wl2.wine_id AS cand_wine_id,
                           COUNT(DISTINCT wl2.user_id) AS co_like_users
                    FROM wine_likes wl2
                    JOIN base_likers b ON b.user_id = wl2.user_id
                    WHERE wl2.wine_id NOT IN :liked
                    GROUP BY wl2.wine_id
                ),
                pops AS (
                    SELECT wine_id, COUNT(DISTINCT user_id) AS pop
                    FROM wine_likes
                    GROUP BY wine_id
                ),
                base_pop AS (
                    SELECT AVG(p.pop) AS avg_base_pop
                    FROM pops p
                    WHERE p.wine_id IN :liked
                )
                SELECT
                    c.cand_wine_id,
                    c.co_like_users,
                    p.pop AS cand_pop,
                    bp.avg_base_pop
                FROM cand c
                JOIN pops p ON p.wine_id = c.cand_wine_id
                CROSS JOIN base_pop bp
                ORDER BY c.co_like_users DESC
                LIMIT :limit
                """
            )
            # LIMIT 는 여유분으로 k*5 정도 가져와 후처리 필터링
            rows = db.execute(
                sql, {"liked": tuple(liked_wine_ids), "limit": int(k * 5)}
            ).mappings().all()

            # 정규화 스코어 계산
            scored = []
            for r in rows:
                co = float(r["co_like_users"])
                cand_pop = max(1.0, float(r["cand_pop"] or 1.0))
                base_pop = max(1.0, float(r["avg_base_pop"] or 1.0))
                score = co / (cand_pop * base_pop) ** 0.5  # 간단 정규화
                scored.append((int(r["cand_wine_id"]), float(score)))

            # 타입 강제 시 필터링(내가 좋아한 와인의 최빈 type 기준)
            if enforce_same_type:
                type_rows = db.execute(
                    text(
                        """
                        SELECT type, COUNT(*) AS cnt
                        FROM wines
                        WHERE id IN :liked
                        GROUP BY type
                        ORDER BY cnt DESC
                        LIMIT 1
                        """
                    ),
                    {"liked": tuple(liked_wine_ids)},
                ).mappings().all()
                target_type = type_rows[0]["type"] if type_rows else None
                if target_type:
                    type_map = {
                        r["_mapping"]["id"]: r["_mapping"]["type"]
                        for r in db.execute(
                            text(
                                "SELECT id, type FROM wines WHERE id IN :ids"
                            ),
                            {"ids": tuple([wid for wid, _ in scored])},
                        ).fetchall()
                    }
                    scored = [(wid, s) for wid, s in scored if type_map.get(wid) == target_type]

            # 상위 k
            scored.sort(key=lambda x: x[1], reverse=True)
            top = scored[:k]

            # 요약 붙이기
            out: List[Dict[str, Any]] = []
            for wid, s in top:
                out.append(
                    {
                        "wine_id": wid,
                        "scores": {
                            "cf_score": float(s),
                            "predicted_rating": None,
                        },
                        "summary": self._get_wine_summary_by_session(db, wid),
                    }
                )
            return out

    # ---------------------------
    # Public: 추천
    # ---------------------------
    def recommend(
        self,
        liked_wine_ids: List[int],
        k: int = 10,
        use_mmr: bool = False,          # (옵션) 다양화 필요 시 후처리 확장 포인트
        enforce_same_type: bool = False,
    ) -> Dict[str, Any]:
        """
        협업 필터링 추천
        - 1순위: ALS 모델(있을 때)
        - 폴백: co-like(ALS 미존재/미로딩 시)
        """
        request_id = str(uuid.uuid4())

        # 가드
        liked_wine_ids = [int(x) for x in (liked_wine_ids or []) if isinstance(x, (int, np.integer))]
        if not liked_wine_ids:
            return {"request_id": request_id, "pool_size": 0, "items": []}

        # 1) ALS 시도
        try:
            self._load_model()

            # 사용자 벡터 = 좋아한 와인의 잠재 벡터 평균
            user_indices = [self.wine_id_to_index[w] for w in liked_wine_ids if w in self.wine_id_to_index]
            if not user_indices:
                # 매핑 안 되는 경우 폴백
                raise RuntimeError("ALS 매핑에 포함되지 않은 wine_id만 입력됨 → fallback")

            user_vector = np.mean([self.model.item_factors[idx] for idx in user_indices], axis=0)

            # 모든 와인에 대한 예측 점수
            scores = np.dot(self.model.item_factors, user_vector)

            # 이미 좋아한 와인은 제외
            for idx in user_indices:
                scores[idx] = -np.inf

            # 상위 k*2 뽑고 필요시 MMR 등 다양화(여기선 생략)
            top_indices = np.argsort(scores)[::-1][: k * 2]

            items: List[Dict[str, Any]] = []
            with get_db_context() as db:
                # enforce_same_type 처리(선택)
                target_type = None
                if enforce_same_type:
                    trows = db.execute(
                        text(
                            """
                            SELECT type, COUNT(*) AS cnt
                            FROM wines
                            WHERE id IN :liked
                            GROUP BY type
                            ORDER BY cnt DESC
                            LIMIT 1
                            """
                        ),
                        {"liked": tuple(liked_wine_ids)},
                    ).mappings().all()
                    target_type = trows[0]["type"] if trows else None

                for idx in top_indices:
                    wid = self.index_to_wine_id.get(int(idx))
                    if wid is None:
                        continue
                    if enforce_same_type and target_type:
                        tr = db.execute(
                            text("SELECT type FROM wines WHERE id=:wid"),
                            {"wid": wid},
                        ).fetchone()
                        if tr and tr._mapping["type"] != target_type:
                            continue

                    score = float(scores[idx])
                    summary = self._get_wine_summary_by_session(db, wid)
                    items.append(
                        {
                            "wine_id": int(wid),
                            "scores": {
                                "cf_score": score,
                                "predicted_rating": min(5.0, max(1.0, score * 2.5 + 3.0)),
                            },
                            "summary": summary,
                        }
                    )
                    if len(items) >= k:
                        break

            return {"request_id": request_id, "pool_size": len(self.wine_id_to_index), "items": items}

        except Exception:
            # 2) 폴백: co-like 기반
            items = self._fallback_colike(liked_wine_ids, k=k, enforce_same_type=enforce_same_type)
            return {
                "request_id": request_id,
                "pool_size": 0,
                "items": items,
                # "note": "fallback_colike"  # 필요하면 주석 해제하여 응답에 표기
            }
