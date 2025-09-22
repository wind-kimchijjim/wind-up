from __future__ import annotations
import logging
from pathlib import Path
from typing import Iterable, Dict, Any, Tuple

import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

# rank 제거
REQUIRED_COLS = ["wine_id", "neighbor_wine_id", "final_score", "text_sim", "taste_sim"]

class ImportResult:
    def __init__(self, total:int, inserted:int, updated:int, skipped:int):
        self.total = total
        self.inserted = inserted
        self.updated = updated
        self.skipped = skipped

class WineNeighborsImportService:
    """
    CSV의 (wine_id, neighbor_wine_id, final_score, text_sim, taste_sim)을
    wine_neighbors 테이블에 배치 업서트로 입력.
    - 자기 자신(neighbor=w)인 행 제거
    - 중복 페어는 score/sim 최대값으로 집계
    - CHUNK 단위 executemany
    """

    def __init__(self, session: Session, chunk_size:int = 1000):
        self.session = session
        self.chunk_size = max(100, int(chunk_size))

    # ---------- public ----------

    def import_csv(self, csv_path: str | Path) -> ImportResult:
        df = self._load_csv(csv_path)
        df = self._clean_and_validate(df)
        return self._upsert_dataframe(df)

    # ---------- internal ----------

    def _load_csv(self, csv_path: str | Path) -> pd.DataFrame:
        p = Path(csv_path)
        logger.info(f"[wine_neighbors] CSV 로드: {p}")
        df = pd.read_csv(p)
        df.columns = [c.strip().lstrip("\ufeff") for c in df.columns]
        return df

    def _clean_and_validate(self, df: pd.DataFrame) -> pd.DataFrame:
        # 필수 컬럼 보장/정렬
        for c in REQUIRED_COLS:
            if c not in df.columns:
                df[c] = pd.NA
        df = df[REQUIRED_COLS].copy()

        # 타입 캐스팅
        df["wine_id"] = pd.to_numeric(df["wine_id"], errors="coerce").astype("Int64")
        df["neighbor_wine_id"] = pd.to_numeric(df["neighbor_wine_id"], errors="coerce").astype("Int64")
        df["final_score"] = pd.to_numeric(df["final_score"], errors="coerce")
        df["text_sim"] = pd.to_numeric(df["text_sim"], errors="coerce")
        df["taste_sim"] = pd.to_numeric(df["taste_sim"], errors="coerce")

        # 기본 유효성: 필수값 결측 제거
        before = len(df)
        df = df.dropna(subset=["wine_id", "neighbor_wine_id", "final_score"])
        after = len(df)
        if before - after > 0:
            logger.warning(f"[wine_neighbors] 결측으로 {before - after}행 제거")

        # 자기 자신 제거
        before = len(df)
        df = df[df["wine_id"] != df["neighbor_wine_id"]]
        if before - len(df) > 0:
            logger.warning(f"[wine_neighbors] 자기 자신 페어 {before - len(df)}행 제거")

        # 음수 score 제거
        df = df[df["final_score"] >= 0]

        # 중복 페어 처리: (wine_id, neighbor_wine_id) 기준 score/sim 최대값
        df = (df
              .groupby(["wine_id", "neighbor_wine_id"], as_index=False)
              .agg({
                  "final_score": "max",
                  "text_sim": "max",
                  "taste_sim": "max"
              }))

        # Int64 -> int 변환
        for col in ["wine_id", "neighbor_wine_id"]:
            df[col] = df[col].astype(int)

        logger.info(f"[wine_neighbors] 정리된 행 수: {len(df):,}")
        return df

    def _upsert_dataframe(self, df: pd.DataFrame) -> ImportResult:
        total = len(df)
        inserted, updated, skipped = 0, 0, 0

        # VALUES() 대신 별칭(new) 사용 (MySQL 8.0.20+ 호환)
        sql = text("""
            INSERT INTO wine_neighbors
                (wine_id, neighbor_wine_id, final_score, text_sim, taste_sim)
            VALUES
                (:wine_id, :neighbor_wine_id, :final_score, :text_sim, :taste_sim)
            AS new
            ON DUPLICATE KEY UPDATE
                final_score = GREATEST(new.final_score, wine_neighbors.final_score),
                text_sim    = COALESCE(
                                GREATEST(new.text_sim, wine_neighbors.text_sim),
                                new.text_sim, wine_neighbors.text_sim
                            ),
                taste_sim   = COALESCE(
                                GREATEST(new.taste_sim, wine_neighbors.taste_sim),
                                new.taste_sim, wine_neighbors.taste_sim
                            )
        """)


        rows: Iterable[Dict[str, Any]] = (
            {
                "wine_id": int(r.wine_id),
                "neighbor_wine_id": int(r.neighbor_wine_id),
                "final_score": float(r.final_score),
                "text_sim": None if pd.isna(r.text_sim) else float(r.text_sim),
                "taste_sim": None if pd.isna(r.taste_sim) else float(r.taste_sim),
            }
            for r in df.itertuples(index=False)
        )

        chunk: list[Dict[str, Any]] = []
        for row in rows:
            chunk.append(row)
            if len(chunk) >= self.chunk_size:
                ins, upd = self._exec_chunk(sql, chunk)
                inserted += ins; updated += upd
                chunk.clear()

        if chunk:
            ins, upd = self._exec_chunk(sql, chunk)
            inserted += ins; updated += upd

        logger.info(f"[wine_neighbors] total={total:,}, inserted~={inserted:,}, updated~={updated:,}")
        return ImportResult(total=total, inserted=inserted, updated=updated, skipped=skipped)

    def _exec_chunk(self, sql, chunk: list[Dict[str, Any]]) -> Tuple[int, int]:
        res = self.session.execute(sql, chunk)
        self.session.commit()
        rowcount = res.rowcount or 0
        est_ins = max(0, rowcount // 2)
        est_upd = rowcount - est_ins
        return est_ins, est_upd
