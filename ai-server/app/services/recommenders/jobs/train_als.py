# """
# Train ALS model directly from MySQL (wine_likes), with optional synthetic fallback.

# Outputs (for CFService compatibility):
# - app/artifacts/cf_als/als_model.pkl
# - app/artifacts/cf_als/wine_mapping.pkl
# - app/artifacts/cf_als/model_meta.json

# Modes:
# - auto (default): try real; if insufficient data -> synthetic
# - real: only MySQL data; raise if insufficient
# - synthetic: build interactions from embeddings (CBF) and train ALS

# MySQL connection:
# - Uses app.database.get_db_context() if available.
# - Otherwise, build SQLAlchemy engine from env vars:
#   DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME
# """

# import os
# import json
# import pickle
# import argparse
# from pathlib import Path
# from typing import Tuple, Dict

# import numpy as np
# import pandas as pd
# from scipy.sparse import csr_matrix
# import implicit

# # SQL
# from sqlalchemy import text
# try:
#     # Preferred: reuse your app's DB context
#     from app.database import get_db_context  # type: ignore
#     HAVE_APP_DB = True
# except Exception:
#     HAVE_APP_DB = False
#     from sqlalchemy import create_engine


# # ---------- Defaults ----------
# ARTIFACT_DIR_DEFAULT = Path("app/artifacts/cf_als")
# EMB_PATH_DEFAULT     = Path("app/artifacts/cbf_e5/embeddings.npy")


# # ---------- DB Helpers ----------
# def _get_engine_from_env():
#     host = os.getenv("DB_HOST", "localhost")
#     port = os.getenv("DB_PORT", "3306")
#     user = os.getenv("DB_USER", "root")
#     pwd  = os.getenv("DB_PASSWORD", "")
#     name = os.getenv("DB_NAME", "wine_db")
#     if pwd:
#         url = f"mysql+pymysql://{user}:{pwd}@{host}:{port}/{name}"
#     else:
#         url = f"mysql+pymysql://{user}@{host}:{port}/{name}"
#     return create_engine(url, pool_pre_ping=True, pool_recycle=3600)


# def fetch_interactions_from_mysql() -> pd.DataFrame:
#     """
#     Read user-wine interactions from wine_likes.
#     Columns returned: user_id (hex), wine_id (int), weight (float=1.0)
#     """
#     sql = text("""
#         SELECT LOWER(HEX(user_uuid)) AS user_id,
#                wine_id,
#                1.0 AS weight
#         FROM wine_likes
#     """)
#     if HAVE_APP_DB:
#         with get_db_context() as db:
#             rows = db.execute(sql).mappings().all()
#             df = pd.DataFrame(rows)
#     else:
#         eng = _get_engine_from_env()
#         with eng.connect() as con:
#             rows = con.execute(sql).mappings().all()
#             df = pd.DataFrame(rows)

#     # enforce types
#     if not df.empty:
#         df["user_id"] = df["user_id"].astype(str)
#         df["wine_id"] = pd.to_numeric(df["wine_id"], errors="coerce").astype("Int64")
#         df["weight"]  = pd.to_numeric(df["weight"], errors="coerce").astype(float)
#         df = df.dropna(subset=["wine_id"]).astype({"wine_id": int})
#     return df


# # ---------- ALS Utilities ----------
# def build_mappings(
#     df: pd.DataFrame,
#     user_col="user_id",
#     item_col="wine_id"
# ) -> Tuple[np.ndarray, np.ndarray, Dict[str, int], Dict[int, int], Dict[int, int]]:
#     users = df[user_col].astype(str).unique()
#     items = df[item_col].astype(int).unique()
#     user_ids = np.array(users)
#     wine_ids = np.array(items)

#     user_idx = {uid: i for i, uid in enumerate(user_ids)}
#     wine_id_to_index = {int(w): i for i, w in enumerate(wine_ids)}
#     index_to_wine_id = {i: int(w) for i, w in enumerate(wine_ids)}
#     return user_ids, wine_ids, user_idx, wine_id_to_index, index_to_wine_id


# def to_csr(
#     df: pd.DataFrame,
#     user_idx: Dict[str, int],
#     wine_id_to_index: Dict[int, int],
#     user_col="user_id",
#     item_col="wine_id",
#     weight_col="weight"
# ) -> csr_matrix:
#     u = df[user_col].astype(str).map(user_idx).values
#     i = df[item_col].astype(int).map(wine_id_to_index).values
#     if weight_col in df.columns:
#         w = df[weight_col].astype(float).values
#     else:
#         w = np.ones(len(df), dtype=np.float32)

#     num_users, num_items = len(user_idx), len(wine_id_to_index)
#     X = csr_matrix((w, (u, i)), shape=(num_users, num_items), dtype=np.float32)
#     return X


# def train_and_save_als(
#     X: csr_matrix,
#     user_ids: np.ndarray,
#     wine_ids: np.ndarray,
#     wine_id_to_index: Dict[int, int],
#     index_to_wine_id: Dict[int, int],
#     artifact_dir: Path,
#     factors: int,
#     iterations: int,
#     reg: float,
#     alpha: float,
#     use_gpu: bool
# ):
#     model = implicit.als.AlternatingLeastSquares(
#         factors=factors,
#         iterations=iterations,
#         regularization=reg,
#         use_gpu=use_gpu
#     )

#     # implicit expects item-user
#     Cui = (X * alpha).tocsr()
#     model.fit(Cui.T)

#     artifact_dir.mkdir(parents=True, exist_ok=True)
#     with open(artifact_dir / "als_model.pkl", "wb") as f:
#         pickle.dump(model, f)
#     with open(artifact_dir / "wine_mapping.pkl", "wb") as f:
#         pickle.dump(
#             {"wine_id_to_index": wine_id_to_index, "index_to_wine_id": index_to_wine_id},
#             f
#         )

#     meta = {
#         "factors": factors,
#         "iterations": iterations,
#         "regularization": reg,
#         "alpha": alpha,
#         "num_users": int(len(user_ids)),
#         "num_items": int(len(wine_ids))
#     }
#     with open(artifact_dir / "model_meta.json", "w", encoding="utf-8") as f:
#         json.dump(meta, f, indent=2, ensure_ascii=False)

#     print(f"[OK] ALS model saved to {artifact_dir}")


# # ---------- Synthetic Fallback (from embeddings) ----------
# def synthesize_from_embeddings(emb_path: Path, topk: int = 5):
#     import faiss
#     emb = np.load(emb_path).astype("float32")
#     if emb.ndim != 2:
#         raise ValueError("embeddings.npy must be 2-D array")
#     faiss.normalize_L2(emb)
#     index = faiss.IndexFlatIP(emb.shape[1])
#     index.add(emb)
#     D, I = index.search(emb, topk + 1)

#     rows, cols, vals = [], [], []
#     n = emb.shape[0]
#     for i in range(n):
#         rows.append(i); cols.append(i); vals.append(1.0)  # self-like
#         for j, s in zip(I[i], D[i]):
#             if j == i:
#                 continue
#             rows.append(i); cols.append(int(j)); vals.append(max(float(s), 0.0))

#     X = csr_matrix((vals, (rows, cols)), shape=(n, n), dtype=np.float32)
#     # synthetic users (one per item)
#     user_ids = np.array([f"synthetic_{i}" for i in range(n)])
#     wine_ids = np.arange(n, dtype=int)
#     wine_id_to_index = {int(w): i for i, w in enumerate(wine_ids)}
#     index_to_wine_id = {i: int(w) for i, w in enumerate(wine_ids)}
#     return X, user_ids, wine_ids, wine_id_to_index, index_to_wine_id


# # ---------- Main ----------
# def main():
#     parser = argparse.ArgumentParser()
#     parser.add_argument("--mode", choices=["auto", "real", "synthetic"], default="auto")
#     parser.add_argument("--artifact_dir", type=str, default=str(ARTIFACT_DIR_DEFAULT))
#     parser.add_argument("--emb_path", type=str, default=str(EMB_PATH_DEFAULT))
#     parser.add_argument("--min_rows", type=int, default=500, help="Minimum interactions to consider 'real' viable")
#     parser.add_argument("--factors", type=int, default=64)
#     parser.add_argument("--iterations", type=int, default=20)
#     parser.add_argument("--regularization", type=float, default=0.01)
#     parser.add_argument("--alpha", type=float, default=40.0)
#     parser.add_argument("--use_gpu", action="store_true")
#     args = parser.parse_args()

#     artifact_dir = Path(args.artifact_dir)

#     if args.mode in ("auto", "real"):
#         df = fetch_interactions_from_mysql()
#         if not df.empty and len(df) >= args.min_rows:
#             print(f"✅ Using REAL interactions: {len(df):,} rows")
#             user_ids, wine_ids, user_idx, wine_id_to_index, index_to_wine_id = build_mappings(df)
#             X = to_csr(df, user_idx, wine_id_to_index)
#             return train_and_save_als(
#                 X, user_ids, wine_ids, wine_id_to_index, index_to_wine_id,
#                 artifact_dir, args.factors, args.iterations, args.regularization,
#                 args.alpha, args.use_gpu
#             )
#         elif args.mode == "real":
#             raise ValueError(f"Not enough real interactions ({len(df)} < {args.min_rows}).")

#         print(f"⚠️ REAL data insufficient ({len(df) if not df.empty else 0}). Falling back to SYNTHETIC.")

#     # synthetic mode
#     emb_path = Path(args.emb_path)
#     if not emb_path.exists():
#         raise FileNotFoundError(f"Embeddings not found for synthetic mode: {emb_path}")
#     X, user_ids, wine_ids, wine_id_to_index, index_to_wine_id = synthesize_from_embeddings(emb_path, topk=5)
#     return train_and_save_als(
#         X, user_ids, wine_ids, wine_id_to_index, index_to_wine_id,
#         artifact_dir, args.factors, args.iterations, args.regularization,
#         args.alpha, args.use_gpu
#     )


# if __name__ == "__main__":
#     main()
