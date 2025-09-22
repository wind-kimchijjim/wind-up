# app/services/recommenders/cf_service.py

import os
import pickle
import uuid
from typing import List, Dict, Any, Optional
from pathlib import Path
import numpy as np
from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy.exc import OperationalError  # <<< CHANGED

from app.database import get_db_context


class CFService:
    def __init__(self):
        self.model = None
        self.wine_id_to_index: Dict[int, int] = {}
        self.index_to_wine_id: Dict[int, int] = {}
        self.model_path = Path(__file__).parent.parent.parent / "artifacts" / "cf_als"

    def _load_model(self):
        if self.model is not None:
            return
        model_file = self.model_path / "als_model.pkl"
        mapping_file = self.model_path / "wine_mapping.pkl"
        if not model_file.exists() or not mapping_file.exists():
            raise FileNotFoundError("ALS 모델 파일이 없습니다. 폴백(co-like)으로 진행합니다.")
        with open(model_file, "rb") as f:
            self.model = pickle.load(f)
        with open(mapping_file, "rb") as f:
            mapping_data = pickle.load(f)
            self.wine_id_to_index = mapping_data["wine_id_to_index"]
            self.index_to_wine_id = mapping_data["index_to_wine_id"]

    def _get_wine_summary_by_session(self, db: Session, wine_id: int) -> Optional[Dict[str, Any]]:
        row = db.execute(
            text("""
                SELECT id, name, type, price, rating, img_url
                FROM wines
                WHERE id = :wine_id
            """),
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


    def _fallback_content_neighbors(
        self,
        liked_wine_ids: List[int],
        k: int,
        enforce_same_type: bool = False,
    ) -> List[Dict[str, Any]]:
        """
        wine_neighbors 테이블(콘텐츠 유사도 사전 계산)에서
        liked_wine_ids의 이웃들을 모아 상위 k개 추천
        - 점수는 final_score 기준으로 집계 (다수 base의 경우 MAX 사용)
        """
        if not liked_wine_ids:
            return []

        with get_db_context() as db:
            # liked들의 이웃을 모으되, 이미 좋아요한 아이디는 제외
            # 같은 후보가 여러 base_wine에 걸쳐 있을 수 있으니 집계
            rows = db.execute(
                text("""
                    SELECT
                        wn.neighbor_wine_id AS wid,
                        MAX(wn.final_score) AS s,
                        MAX(wn.text_sim)   AS ts,
                        MAX(wn.taste_sim)  AS tt
                    FROM wine_neighbors wn
                    WHERE wn.wine_id IN :ids
                    AND wn.neighbor_wine_id NOT IN :ids
                    GROUP BY wn.neighbor_wine_id
                    ORDER BY s DESC
                    LIMIT :limit
                """),
                {"ids": tuple(liked_wine_ids), "limit": int(k * 3)}  # 여유분 가져와 타입필터 등에 대비
            ).mappings().all()

            cand = [(int(r["wid"]), float(r["s"] or 0.0),
                    (float(r["ts"]) if r["ts"] is not None else None),
                    (float(r["tt"]) if r["tt"] is not None else None))
                    for r in rows]

            # enforce_same_type이면, liked들의 최빈 type만 남김
            if enforce_same_type and cand:
                trow = db.execute(
                    text("""
                        SELECT type, COUNT(*) AS cnt
                        FROM wines
                        WHERE id IN :ids
                        GROUP BY type
                        ORDER BY cnt DESC
                        LIMIT 1
                    """),
                    {"ids": tuple(liked_wine_ids)}
                ).mappings().first()
                base_type = trow["type"] if trow else None
                if base_type:
                    type_map = {
                        m["_mapping"]["id"]: m["_mapping"]["type"]
                        for m in db.execute(
                            text("SELECT id, type FROM wines WHERE id IN :ids"),
                            {"ids": tuple([wid for (wid, *_ ) in cand])}
                        ).fetchall()
                    }
                    cand = [(wid, s, ts, tt) for (wid, s, ts, tt) in cand if type_map.get(wid) == base_type]

            cand = cand[:k]

            out: List[Dict[str, Any]] = []
            for wid, s, ts, tt in cand:
                out.append({
                    "wine_id": wid,
                    "scores": {
                        "final_score": s,
                        **({"text_sim": ts} if ts is not None else {}),
                        **({"taste_sim": tt} if tt is not None else {}),
                    },
                    "summary": self._get_wine_summary_by_session(db, wid),
                })
            return out


    # ---------------------------
    # Fallback: co-like
    # ---------------------------
    def _fallback_colike(
        self,
        liked_wine_ids: List[int],
        k: int,
        enforce_same_type: bool = False,
    ) -> List[Dict[str, Any]]:
        if not liked_wine_ids:
            return []

        with get_db_context() as db:
            sql = text("""
                WITH base_likers AS (
                    SELECT DISTINCT user_uuid                     -- <<< CHANGED
                    FROM wine_likes
                    WHERE wine_id IN :liked
                ),
                cand AS (
                    SELECT wl2.wine_id AS cand_wine_id,
                           COUNT(DISTINCT wl2.user_uuid) AS co_like_users  -- <<< CHANGED
                    FROM wine_likes wl2
                    JOIN base_likers b ON b.user_uuid = wl2.user_uuid      -- <<< CHANGED
                    WHERE wl2.wine_id NOT IN :liked
                    GROUP BY wl2.wine_id
                ),
                pops AS (
                    SELECT wine_id, COUNT(DISTINCT user_uuid) AS pop       -- <<< CHANGED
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
            """)

            try:
                rows = db.execute(
                    sql, {"liked": tuple(liked_wine_ids), "limit": int(k * 5)}
                ).mappings().all()
            except OperationalError:
                # 안전 폴백: co-like가 스키마 이슈 등으로 실패하면 빈 결과 반환
                return []

            scored = []
            for r in rows:
                co = float(r["co_like_users"])
                cand_pop = max(1.0, float(r["cand_pop"] or 1.0))
                base_pop = max(1.0, float(r["avg_base_pop"] or 1.0))
                score = co / (cand_pop * base_pop) ** 0.5
                scored.append((int(r["cand_wine_id"]), float(score)))

            if enforce_same_type and scored:
                type_rows = db.execute(
                    text("""
                        SELECT type, COUNT(*) AS cnt
                        FROM wines
                        WHERE id IN :liked
                        GROUP BY type
                        ORDER BY cnt DESC
                        LIMIT 1
                    """),
                    {"liked": tuple(liked_wine_ids)},
                ).mappings().all()
                target_type = type_rows[0]["type"] if type_rows else None
                if target_type:
                    type_map = {
                        r["_mapping"]["id"]: r["_mapping"]["type"]
                        for r in db.execute(
                            text("SELECT id, type FROM wines WHERE id IN :ids"),
                            {"ids": tuple([wid for wid, _ in scored])},
                        ).fetchall()
                    }
                    scored = [(wid, s) for wid, s in scored if type_map.get(wid) == target_type]

            scored.sort(key=lambda x: x[1], reverse=True)
            top = scored[:k]

            out: List[Dict[str, Any]] = []
            for wid, s in top:
                out.append({
                    "wine_id": wid,
                    "scores": {"cf_score": float(s), "predicted_rating": None},
                    "summary": self._get_wine_summary_by_session(db, wid),
                })
            return out

    # ---------------------------
    # Public
    # ---------------------------
    def recommend(
        self,
        liked_wine_ids: List[int],
        k: int = 10,
        use_mmr: bool = False,
        enforce_same_type: bool = False,
    ) -> Dict[str, Any]:
        request_id = str(uuid.uuid4())

        # 좋아요 비었으면 바로 안내용 플래그 포함해 반환  # <<< CHANGED
        liked_wine_ids = [int(x) for x in (liked_wine_ids or []) if isinstance(x, (int, np.integer))]
        if not liked_wine_ids:
            return {
                "request_id": request_id,
                "pool_size": 0,
                "items": [],
                "needs_likes": True,
                "message": "관심 와인을 등록해주세요",
            }

        try:
            self._load_model()
            user_indices = [self.wine_id_to_index[w] for w in liked_wine_ids if w in self.wine_id_to_index]
            if not user_indices:
                raise RuntimeError("ALS 매핑에 포함되지 않은 wine_id만 입력됨 → fallback")

            user_vector = np.mean([self.model.item_factors[idx] for idx in user_indices], axis=0)
            scores = np.dot(self.model.item_factors, user_vector)
            for idx in user_indices:
                scores[idx] = -np.inf

            top_indices = np.argsort(scores)[::-1][: k * 2]

            items: List[Dict[str, Any]] = []
            with get_db_context() as db:
                target_type = None
                if enforce_same_type:
                    trows = db.execute(
                        text("""
                            SELECT type, COUNT(*) AS cnt
                            FROM wines
                            WHERE id IN :liked
                            GROUP BY type
                            ORDER BY cnt DESC
                            LIMIT 1
                        """),
                        {"liked": tuple(liked_wine_ids)},
                    ).mappings().all()
                    target_type = trows[0]["type"] if trows else None

                for idx in top_indices:
                    wid = self.index_to_wine_id.get(int(idx))
                    if wid is None:
                        continue
                    if enforce_same_type and target_type:
                        tr = db.execute(text("SELECT type FROM wines WHERE id=:wid"), {"wid": wid}).fetchone()
                        if tr and tr._mapping["type"] != target_type:
                            continue

                    score = float(scores[idx])
                    summary = self._get_wine_summary_by_session(db, wid)
                    items.append({
                        "wine_id": int(wid),
                        "scores": {
                            "cf_score": score,
                            "predicted_rating": min(5.0, max(1.0, score * 2.5 + 3.0)),
                        },
                        "summary": summary,
                    })
                    if len(items) >= k:
                        break

            return {
                "request_id": request_id,
                "pool_size": len(self.wine_id_to_index),
                "items": items,
                "needs_likes": False,  # <<< CHANGED
            }

        except Exception:
            # 1) 콘텐츠 유사도(사전계산 이웃) 우선
            items = self._fallback_content_neighbors(liked_wine_ids, k=k, enforce_same_type=enforce_same_type)
            msg = None

            # 2) 없으면 co-like
            if not items:
                items = self._fallback_colike(liked_wine_ids, k=k, enforce_same_type=enforce_same_type)
                msg = "협업 신호가 부족해 유사/공동선호 기반으로 추천했어요." if items else msg

            # 3) (선택) 최후 안전망: 인기 기반
            if not items:
                # 간단 인기 폴백 (원하면 생략 가능)
                items = self._fallback_popular(liked_wine_ids, k=k, enforce_same_type=enforce_same_type) \
                        if hasattr(self, "_fallback_popular") else []
                if items:
                    msg = "데이터가 부족해 인기 기반으로 추천했어요."
                else:
                    msg = "아직 추천을 생성할 충분한 데이터가 없습니다. 관심 와인을 더 등록해 주세요."

            return {
                "request_id": request_id,
                "pool_size": 0,
                "items": items,
                "needs_likes": False,
                "message": msg,
            }

