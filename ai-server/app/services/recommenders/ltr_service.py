# import os
# import pickle
# import uuid
# from pathlib import Path
# from typing import List, Dict, Any
# import numpy as np
# import lightgbm as lgb

# from app.database import get_db_context
# from sqlalchemy import text


# class LTRService:
#     def __init__(self):
#         self.model = None
#         self.model_path = Path(__file__).parent.parent.parent / "artifacts" / "ltr" / "lgbm_ranker.pkl"

#     def _load_model(self):
#         if self.model is None:
#             if not self.model_path.exists():
#                 raise FileNotFoundError("LTR 모델이 아직 학습되지 않았습니다.")
#             with open(self.model_path, "rb") as f:
#                 self.model = pickle.load(f)

#     def recommend(self, k: int = 5) -> Dict[str, Any]:
#         """
#         인기 와인 랭킹 추천
#         - 특징: expert_rating, expert_rating_count, rating, like_count
#         - 출력: 상위 k개 와인
#         """
#         request_id = str(uuid.uuid4())
#         self._load_model()

#         with get_db_context() as db:
#             sql = text("""
#                 SELECT w.id, w.name, w.type, w.price, w.rating, w.img_url,
#                        w.expert_rating, w.expert_rating_count,
#                        (SELECT COUNT(*) FROM wine_likes wl WHERE wl.wine_id = w.id) AS like_count
#                 FROM wines w
#                 LIMIT 5000
#             """)
#             rows = db.execute(sql).mappings().all()

#         if not rows:
#             return {"request_id": request_id, "items": []}

#         features = []
#         wine_ids = []
#         summaries = []
#         for r in rows:
#             wine_ids.append(r["id"])
#             features.append([
#                 r["expert_rating"] or 0.0,
#                 r["expert_rating_count"] or 0,
#                 r["rating"] or 0.0,
#                 r["like_count"] or 0,
#             ])
#             summaries.append({
#                 "wine_id": r["id"],
#                 "name": r["name"],
#                 "type": r["type"],
#                 "price": r["price"],
#                 "rating": r["rating"],
#                 "img_url": r["img_url"],
#             })

#         X = np.array(features)
#         preds = self.model.predict(X)

#         ranked = sorted(
#             zip(wine_ids, preds, summaries), key=lambda x: x[1], reverse=True
#         )[:k]

#         items = [
#             {"wine_id": wid, "score": float(score), "summary": summary}
#             for wid, score, summary in ranked
#         ]
#         return {"request_id": request_id, "items": items}
