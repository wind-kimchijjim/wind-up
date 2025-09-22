"""
Collaborative Filtering Service using ALS (Alternating Least Squares)
"""

import os
import pickle
import uuid
from typing import List, Dict, Any, Optional
from pathlib import Path
import numpy as np
from sqlalchemy import text

from app.database import get_db_context


class CFService:
    def __init__(self):
        self.model = None
        self.wine_id_to_index = {}
        self.index_to_wine_id = {}
        self.model_path = Path(__file__).parent.parent.parent / "artifacts" / "cf_als"

    def _load_model(self):
        """ALS 모델과 매핑 정보 로드"""
        if self.model is not None:
            return

        model_file = self.model_path / "als_model.pkl"
        mapping_file = self.model_path / "wine_mapping.pkl"

        if not model_file.exists() or not mapping_file.exists():
            raise FileNotFoundError("ALS 모델 파일이 없습니다. 먼저 모델을 학습시켜주세요.")

        with open(model_file, "rb") as f:
            self.model = pickle.load(f)

        with open(mapping_file, "rb") as f:
            mapping_data = pickle.load(f)
            self.wine_id_to_index = mapping_data["wine_id_to_index"]
            self.index_to_wine_id = mapping_data["index_to_wine_id"]

    def _get_wine_summary(self, wine_id: int) -> Optional[Dict[str, Any]]:
        """와인 기본 정보 조회"""
        with get_db_context() as db:
            sql = text(
                """
                SELECT id, name, type, price, rating, img_url
                FROM wines
                WHERE id = :wine_id
                """
            )
            result = db.execute(sql, {"wine_id": wine_id}).fetchone()

            if result:
                return {
                    "wine_id": result.id,
                    "name": result.name,
                    "type": result.type,
                    "price": result.price,
                    "rating": float(result.rating) if result.rating else None,
                    "img_url": result.img_url,
                }
            return None

    def recommend(
        self,
        liked_wine_ids: List[int],
        k: int = 10,
        use_mmr: bool = False,
        enforce_same_type: bool = False,
    ) -> Dict[str, Any]:
        """
        협업 필터링 기반 와인 추천
        Args:
            liked_wine_ids: 사용자가 좋아하는 와인 ID 목록
            k: 추천할 와인 개수
            use_mmr: MMR (Maximal Marginal Relevance) 사용 여부
            enforce_same_type: 같은 타입만 추천할지 여부
        Returns:
            추천 결과 딕셔너리
        """
        try:
            self._load_model()
            request_id = str(uuid.uuid4())

            # 사용자가 좋아하는 와인을 인덱스로 변환
            user_indices = [
                self.wine_id_to_index[wine_id]
                for wine_id in liked_wine_ids
                if wine_id in self.wine_id_to_index
            ]
            if not user_indices:
                return {"request_id": request_id, "pool_size": 0, "items": []}

            # 사용자 벡터 = 좋아한 와인의 잠재 벡터 평균
            user_vector = np.mean(
                [self.model.item_factors[idx] for idx in user_indices], axis=0
            )

            # 모든 와인에 대한 예측 점수
            scores = np.dot(self.model.item_factors, user_vector)

            # 이미 좋아한 와인은 제외
            for idx in user_indices:
                scores[idx] = -np.inf

            # 상위 k개 선택
            top_indices = np.argsort(scores)[::-1][: k * 2]  # 여유분 확보

            items = []
            for idx in top_indices[:k]:
                wine_id = self.index_to_wine_id[idx]
                score = float(scores[idx])
                summary = self._get_wine_summary(wine_id)
                items.append(
                    {
                        "wine_id": wine_id,
                        "scores": {
                            "cf_score": score,
                            "predicted_rating": min(
                                5.0, max(1.0, score * 2.5 + 3.0)
                            ),
                        },
                        "summary": summary,
                    }
                )

            return {
                "request_id": request_id,
                "pool_size": len(self.wine_id_to_index),
                "items": items,
            }

        except Exception as e:
            return {
                "request_id": str(uuid.uuid4()),
                "pool_size": 0,
                "items": [],
                "error": str(e),
            }
