# """
# Train LightGBM Ranker for Popular Wine Recommendation
# - Features: expert_rating, expert_rating_count, rating, like_count
# - Target: (rating + 0.1 * like_count)
# - Output: app/artifacts/ltr/lgbm_ranker.pkl
# """

# import os
# import pickle
# from pathlib import Path
# import numpy as np
# import lightgbm as lgb
# from sqlalchemy import text
# from app.database import get_db_context

# ARTIFACT_DIR = Path("app/artifacts/ltr")
# ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)


# def main():
#     with get_db_context() as db:
#         sql = text("""
#             SELECT w.id, w.expert_rating, w.expert_rating_count,
#                    w.rating,
#                    (SELECT COUNT(*) FROM wine_likes wl WHERE wl.wine_id = w.id) AS like_count
#             FROM wines w
#         """)
#         rows = db.execute(sql).mappings().all()

#     if not rows:
#         print("⚠️ No wines found in database. Training skipped.")
#         return

#     X = []
#     y = []  # label = popularity proxy
#     for r in rows:
#         X.append([
#             r["expert_rating"] or 0.0,
#             r["expert_rating_count"] or 0,
#             r["rating"] or 0.0,
#             r["like_count"] or 0,
#         ])
#         y.append((r["rating"] or 0.0) + 0.1 * (r["like_count"] or 0))

#     X = np.array(X)
#     y = np.array(y)

#     train = lgb.Dataset(X, label=y)

#     model = lgb.train(
#         {"objective": "regression", "metric": "rmse"},
#         train,
#         num_boost_round=100
#     )

#     with open(ARTIFACT_DIR / "lgbm_ranker.pkl", "wb") as f:
#         pickle.dump(model, f)

#     print("✅ LTR 모델 학습 완료 →", ARTIFACT_DIR / "lgbm_ranker.pkl")


# if __name__ == "__main__":
#     main()
