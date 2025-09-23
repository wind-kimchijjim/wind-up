import os
import pickle
import uuid
from pathlib import Path
from typing import Dict, Any, Optional
import numpy as np
from sqlalchemy import text

from app.database import get_db_context


class LTRService:
    def __init__(
        self,
        k_default: int = 5,
        model_path: Optional[Path] = None,
        # Fallback base-weights (sum ≈ 1.0; will be rebalanced dynamically)
        w_bayes: float = 0.4,
        w_expert: float = 0.3,
        w_wilson: float = 0.3,
        # Bayesian prior strength (m ~ pseudo sample size for rating)
        bayes_m: int = 50,
        # Wilson prior for impressions proxy when only likes exist
        wilson_prior: int = 10,
        # Wilson z-score (95% CI)
        wilson_z: float = 1.96,
        # Dynamic expert decay: larger → faster down-weight as user signals accumulate
        expert_decay_alpha: float = 0.02,
        # Upper bound of candidates to score
        limit_n: int = 5000,
    ):
        self.model = None
        self.k_default = k_default
        self.limit_n = limit_n

        self.model_path = model_path or (Path(__file__).parent.parent.parent / "artifacts" / "ltr" / "lgbm_ranker.pkl")

        # base weights
        self.w_bayes_base = w_bayes
        self.w_expert_base = w_expert
        self.w_wilson_base = w_wilson

        # params
        self.bayes_m = bayes_m
        self.wilson_prior = wilson_prior
        self.wilson_z = wilson_z
        self.expert_decay_alpha = expert_decay_alpha

    # ---------------- utils ----------------
    @staticmethod
    def _safe_minmax(arr: np.ndarray) -> np.ndarray:
        if arr.size == 0:
            return arr
        amin, amax = float(np.min(arr)), float(np.max(arr))
        if amax - amin < 1e-12:
            return np.zeros_like(arr, dtype=float)
        return (arr - amin) / (amax - amin)

    @staticmethod
    def _coalesce(x, default):
        return x if x is not None else default

    def _bayesian_mean(self, R: np.ndarray, v: np.ndarray, C: float, m: int) -> np.ndarray:
        v = v.astype(float)
        denom = v + m
        denom = np.where(denom <= 0, 1.0, denom)
        return (v / denom) * R + (m / denom) * C

    def _expert_score(self, expert_rating: np.ndarray, expert_count: np.ndarray) -> np.ndarray:
        boost = np.log1p(np.maximum(expert_count, 0.0))
        return np.maximum(expert_rating, 0.0) * (1.0 + 0.05 * boost)

    def _wilson_lower(self, likes: np.ndarray, prior: int, z: float) -> np.ndarray:
        likes = np.maximum(likes.astype(float), 0.0)
        n = likes + prior
        n = np.where(n <= 0, 1.0, n)
        p = likes / n
        z2 = z * z
        num = p + z2 / (2 * n) - z * np.sqrt((p * (1 - p) + z2 / (4 * n)) / n)
        den = 1 + z2 / n
        return num / den

    def _load_model(self):
        if self.model is not None:
            return
        try:
            if self.model_path.exists():
                with open(self.model_path, "rb") as f:
                    self.model = pickle.load(f)
            else:
                self.model = None
        except Exception:
            self.model = None

    # ---------------- main ----------------
    def recommend(self, k: Optional[int] = None) -> Dict[str, Any]:
        """
        인기 와인 추천:
        - 모델 파일이 있으면 모델 점수로 랭킹
        - 모델 파일이 없거나 실패 시, 동적 가중치가 적용된 휴리스틱 점수로 랭킹
        (사용자 평점은 wine_reviews 집계의 평균/개수로 베이지안 계산)
        """
        request_id = str(uuid.uuid4())
        topk = k or self.k_default

        with get_db_context() as db:
            # 리뷰 평균/개수(rating_avg, rating_count), 전역 평균 C, vintage 포함
            sql = text(f"""
                WITH stats AS (
                    SELECT AVG(rating) AS C FROM wine_reviews
                ),
                base AS (
                    SELECT
                        w.id, w.name, w.type, w.price, w.img_url, w.vintage,          -- ADDED vintage
                        COALESCE(r.rating_avg, 0)   AS rating_avg,
                        COALESCE(r.rating_count, 0) AS rating_count,
                        w.expert_rating, w.expert_rating_count,
                        (SELECT COUNT(*) FROM wine_likes wl WHERE wl.wine_id = w.id) AS like_count
                    FROM wines w
                    LEFT JOIN (
                        SELECT wine_id, AVG(rating) AS rating_avg, COUNT(*) AS rating_count
                        FROM wine_reviews
                        GROUP BY wine_id
                    ) r ON r.wine_id = w.id
                    LIMIT {self.limit_n}
                )
                SELECT b.*, s.C
                FROM base b CROSS JOIN stats s
            """)
            rows = db.execute(sql).mappings().all()

        if not rows:
            return {"request_id": request_id, "items": []}

        # tensors
        wine_ids      = np.array([r["id"] for r in rows])
        rating_avg    = np.array([self._coalesce(r["rating_avg"], 0.0) for r in rows], dtype=float)
        rating_count  = np.array([self._coalesce(r["rating_count"], 0) for r in rows], dtype=float)
        like_count    = np.array([self._coalesce(r["like_count"], 0) for r in rows], dtype=float)
        expert_rating = np.array([self._coalesce(r["expert_rating"], 0.0) for r in rows], dtype=float)
        expert_count  = np.array([self._coalesce(r["expert_rating_count"], 0) for r in rows], dtype=float)
        C = float(rows[0]["C"]) if rows else 0.0  # 전역 평균 평점

        # summary: rating 필드를 expert_rating으로 교체, vintage 추가
        summaries = [
            {
                "wine_id": r["id"],
                "name": r["name"],
                "type": r["type"],
                "price": r["price"],
                "expert_rating": r["expert_rating"],     # CHANGED: expert_rating로 응답
                "vintage": r["vintage"],          # ADDED
                "img_url": r["img_url"],
            }
            for r in rows
        ]

        # try model (사용자 평균 평점을 rating 피처로 사용)
        self._load_model()
        if self.model is not None:
            X = np.column_stack([expert_rating, expert_count, rating_avg, like_count])
            try:
                preds = self.model.predict(X)
                order = np.argsort(-preds)[:topk]
                items = [
                    {
                        "wine_id": int(wine_ids[i]),
                        "score": float(preds[i]),
                        "summary": summaries[i],
                        "scoring_mode": "model",
                    }
                    for i in order
                ]
                return {"request_id": request_id, "items": items, "mode": "model"}
            except Exception:
                pass  # fall through to fallback

        # ---- Fallback scoring with dynamic expert down-weighting ----
        bayes  = self._bayesian_mean(R=rating_avg, v=rating_count, C=C, m=self.bayes_m)
        expert = self._expert_score(expert_rating=expert_rating, expert_count=expert_count)
        wilson = self._wilson_lower(likes=like_count, prior=self.wilson_prior, z=self.wilson_z)

        bayes_s  = self._safe_minmax(bayes)
        expert_s = self._safe_minmax(expert)
        wilson_s = self._safe_minmax(wilson)

        signal_level = float(np.mean(like_count)) if like_count.size > 0 else 0.0
        w_expert_eff = self.w_expert_base / (1.0 + self.expert_decay_alpha * max(signal_level, 0.0))

        user_pool = max(0.0, 1.0 - w_expert_eff)
        bw_sum = self.w_bayes_base + self.w_wilson_base
        if bw_sum <= 1e-12:
            w_bayes_eff = user_pool * 0.5
            w_wilson_eff = user_pool * 0.5
        else:
            w_bayes_eff = user_pool * (self.w_bayes_base / bw_sum)
            w_wilson_eff = user_pool * (self.w_wilson_base / bw_sum)

        composite = (w_bayes_eff * bayes_s) + (w_expert_eff * expert_s) + (w_wilson_eff * wilson_s)

        order = np.argsort(-composite)[:topk]
        items = [
            {
                "wine_id": int(wine_ids[i]),
                "score": float(composite[i]),
                "summary": summaries[i],
                "detail": {
                    "bayes": float(bayes[i]),
                    "expert_score": float(expert[i]),
                    "wilson": float(wilson[i]),
                    "weights_effective": {
                        "bayes": float(w_bayes_eff),
                        "expert": float(w_expert_eff),
                        "wilson": float(w_wilson_eff),
                    },
                    "signal_level_mean_like": float(signal_level),
                    "C_global_user_rating_mean": float(C),
                },
                "scoring_mode": "fallback_dynamic",
            }
            for i in order
        ]
        return {"request_id": request_id, "items": items, "mode": "fallback_dynamic"}
