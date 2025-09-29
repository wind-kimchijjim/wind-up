# app/services/recommenders/cf_service.py

import uuid
import math
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import numpy as np
from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy.exc import OperationalError, ProgrammingError  # ← 안전 처리용

from app.database import get_db_context


class CFService:
    def __init__(self):
        # ALS/공동선호 미사용. 경로는 유지하되 사용하지 않음.
        self.model_path = Path(__file__).parent.parent.parent / "artifacts" / "cf_als"
        self._last_quota_debug: Optional[Dict[str, Any]] = None  # 디버그용

    # ---------------------------
    # DB helpers
    # ---------------------------
    def _get_wine_summary_by_session(self, db: Session, wine_id: int) -> Optional[Dict[str, Any]]:
        row = db.execute(
            text("""
                SELECT
                    id,
                    name,
                    type,
                    price,
                    expert_rating,
                    img_url,
                    vintage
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
            "expert_rating": float(m["expert_rating"]) if m["expert_rating"] is not None else None,
            "vintage": m["vintage"],
            "img_url": m["img_url"],
        }

    def _get_wine_summary(self, wine_id: int) -> Optional[Dict[str, Any]]:
        with get_db_context() as db:
            return self._get_wine_summary_by_session(db, wine_id)

    # ---------------------------
    # Taste vectors for MMR (컬럼 없으면 자동 비활성화)
    # ---------------------------
    def _fetch_taste_vectors(self, db: Session, wine_ids: List[int]) -> Dict[int, np.ndarray]:
        """
        wines 테이블에 taste 축(예: sweetness, acidity, body, tannin)이 없거나
        일부 값이 비어 있으면 MMR을 자동 비활성화(빈 dict 반환).
        """
        if not wine_ids:
            return {}
        try:
            rows = db.execute(
                text("""
                    SELECT id, sweetness, acidity, body, tannin
                    FROM wines
                    WHERE id IN :ids
                """),
                {"ids": tuple(wine_ids)}
            ).mappings().all()
        except (OperationalError, ProgrammingError):
            # 컬럼 부재/조회 실패 → 맛 벡터 사용 안 함
            return {}

        vecs: Dict[int, np.ndarray] = {}
        for r in rows:
            rid = int(r["id"])
            comps = [r.get("sweetness"), r.get("acidity"), r.get("body"), r.get("tannin")]
            if any(v is None for v in comps):
                continue
            v = np.array([float(x) for x in comps], dtype=float)
            v = np.clip(v, 0.0, 1.0)  # 0..1
            n = np.linalg.norm(v)
            if n > 0:
                vecs[rid] = v / (n + 1e-12)
        return vecs

    # ---------------------------
    # Quotas (proportional apportionment / Hamilton)
    # ---------------------------
    def _compute_type_quotas(
        self,
        liked_counts_by_type: Dict[Optional[str], int],
        k: int,
        ensure_min1: bool = False,
    ) -> Dict[Optional[str], int]:
        """
        관심 타입 비율에 따라 k개 슬롯을 타입별 배분(Hamilton).
        ensure_min1=True면 관심에 등장한 타입은 최소 1개 보장.
        """
        counts = {t: c for t, c in liked_counts_by_type.items() if t is not None and c > 0}
        if not counts or k <= 0:
            return {}

        total = sum(counts.values())
        shares: Dict[Optional[str], float] = {t: (c / total) * k for t, c in counts.items()}
        quotas: Dict[Optional[str], int] = {t: int(math.floor(s)) for t, s in shares.items()}

        assigned = sum(quotas.values())
        remainders = sorted(((t, shares[t] - quotas[t]) for t in shares), key=lambda x: x[1], reverse=True)
        i = 0
        while assigned < k and i < len(remainders):
            t, _ = remainders[i]
            quotas[t] += 1
            assigned += 1
            i += 1

        if ensure_min1:
            zeros = [t for t, q in quotas.items() if q == 0]
            for t in zeros:
                quotas[t] = 1
            extra = sum(quotas.values()) - k
            if extra > 0:
                take_from = sorted([t for t in quotas if quotas[t] > 1], key=lambda t: shares[t], reverse=True)
                j = 0
                while extra > 0 and j < len(take_from):
                    t = take_from[j]
                    if quotas[t] > 1:
                        quotas[t] -= 1
                        extra -= 1
                    else:
                        j += 1
                if extra > 0:
                    order = sorted(quotas.keys(), key=lambda t: shares[t], reverse=True)
                    p = 0
                    while extra > 0 and p < len(order):
                        t = order[p]
                        if quotas[t] > 0:
                            quotas[t] -= 1
                            extra -= 1
                        p += 1

        # 최종 보정
        total_q = sum(quotas.values())
        if total_q != k:
            if total_q < k:
                add = k - total_q
                order = sorted(shares.keys(), key=lambda t: shares[t], reverse=True)
                p = 0
                while add > 0:
                    t = order[p % len(order)]
                    quotas[t] += 1
                    add -= 1
                    p += 1
            else:
                rem = total_q - k
                order = sorted(shares.keys(), key=lambda t: shares[t], reverse=True)
                q = 0
                while rem > 0 and q < len(order):
                    t = order[q]
                    if quotas[t] > 0:
                        quotas[t] -= 1
                        rem -= 1
                    q += 1

        return quotas

    # ---------------------------
    # MMR selector
    # ---------------------------
    def _mmr_select(
        self,
        scored: List[Tuple[int, float, float, float, int, float, Optional[str]]],
        k: int,
        quotas: Dict[Optional[str], int],
        taste_vecs: Dict[int, np.ndarray],
        mmr_lambda: float = 0.7,
    ) -> List[int]:
        """
        scored: [(wid, final, ts, tt, ov, ov_ratio_t, type)]
        quotas: {type: slots}
        taste_vecs: {wid: unit_vector}  # 없으면 유사도 0
        mmr_lambda: 1에 가까울수록 관련성↑, 0에 가까울수록 다양성↑
        """
        def cos(a: Optional[np.ndarray], b: Optional[np.ndarray]) -> float:
            if a is None or b is None:
                return 0.0
            return float(np.dot(a, b))

        by_id = {wid: (wid, s, ts, tt, ov, ov_ratio_t, t) for (wid, s, ts, tt, ov, ov_ratio_t, t) in scored}
        cand_ids = [wid for (wid, *_rest) in scored]
        used_by_type = {t: 0 for t in quotas.keys()}
        selected: List[int] = []

        while cand_ids and len(selected) < k:
            best_id, best_score = None, -1e9
            for wid in cand_ids:
                _, rel, *_tail, t = by_id[wid]
                # 쿼터 초과 타입은 제외
                if t in quotas and used_by_type.get(t, 0) >= quotas[t]:
                    continue

                # 다양성 패널티: 선택된 것들과의 최대 코사인 유사도
                if selected:
                    sim_max = 0.0
                    v = taste_vecs.get(wid)
                    for sel in selected:
                        sim_max = max(sim_max, cos(v, taste_vecs.get(sel)))
                else:
                    sim_max = 0.0

                mmr = mmr_lambda * rel - (1.0 - mmr_lambda) * sim_max
                if mmr > best_score:
                    best_score, best_id = mmr, wid

            if best_id is None:
                break

            selected.append(best_id)
            t_sel = by_id[best_id][-1]
            if t_sel in quotas:
                used_by_type[t_sel] = used_by_type.get(t_sel, 0) + 1
            cand_ids.remove(best_id)

        # 쿼터 미충족 시 전역 순으로 채우기
        if len(selected) < k:
            used = set(selected)
            for wid in cand_ids:
                _, _, *_tail, t = by_id[wid]
                if t in quotas and used_by_type.get(t, 0) >= quotas[t]:
                    continue
                selected.append(wid)
                if t in quotas:
                    used_by_type[t] = used_by_type.get(t, 0) + 1
                if len(selected) >= k:
                    break

        return selected

    # ---------------------------
    # Content-based with proportional quotas + (optional) MMR
    # ---------------------------
    def _content_neighbors_with_quotas(
        self,
        liked_wine_ids: List[int],
        k: int,
        enforce_same_type: bool = False,
        ensure_min1: bool = False,          # 타입 등장 시 최소 1개 보장 여부
        alpha: float = 0.6,                 # text_sim 가중치
        overlap_weight: float = 0.15,       # 공통 등장 비율 가중(0~0.3 권장)
        use_mmr: bool = True,
        mmr_lambda: float = 0.7,
    ) -> List[Dict[str, Any]]:
        """
        1) 관심 와인의 종합 취향: AVG(text_sim, taste_sim) + 타입별 overlap 가중으로 final_score(0~1) 계산
        2) 타입 비율 기반 쿼터(Hamilton)로 슬롯 배분 (ensure_min1 옵션)
        3) (옵션) 쿼터 내에서 MMR로 유사 후보 중복 억제
        """
        if not liked_wine_ids:
            return []

        with get_db_context() as db:
            # 관심 타입 분포
            type_rows = db.execute(
                text("""
                    SELECT type, COUNT(*) AS cnt
                    FROM wines
                    WHERE id IN :ids
                    GROUP BY type
                """),
                {"ids": tuple(liked_wine_ids)}
            ).mappings().all()
            liked_counts_by_type: Dict[Optional[str], int] = {r["type"]: int(r["cnt"]) for r in type_rows}

            # 후보 수집: AVG + overlap_cnt
            rows = db.execute(
                text("""
                    SELECT
                        wn.neighbor_wine_id          AS wid,
                        AVG(wn.text_sim)             AS ts_avg,
                        AVG(wn.taste_sim)            AS tt_avg,
                        COUNT(DISTINCT wn.wine_id)   AS overlap_cnt
                    FROM wine_neighbors wn
                    WHERE wn.wine_id IN :ids
                      AND wn.neighbor_wine_id NOT IN :ids
                    GROUP BY wn.neighbor_wine_id
                    ORDER BY ts_avg DESC
                    LIMIT :limit
                """),
                {"ids": tuple(liked_wine_ids), "limit": int(max(k * 8, k))}
            ).mappings().all()

            cand_raw: List[Tuple[int, float, float, int]] = [
                (int(r["wid"]),
                 float(r["ts_avg"]) if r["ts_avg"] is not None else 0.0,
                 float(r["tt_avg"]) if r["tt_avg"] is not None else 0.0,
                 int(r["overlap_cnt"] or 0))
                for r in rows
            ]
            if not cand_raw:
                self._last_quota_debug = {
                    "ensure_min1": ensure_min1,
                    "liked_counts_by_type": liked_counts_by_type,
                    "computed_quotas": {},
                    "note": "no candidates",
                }
                return []

            # 타입 맵
            cand_ids = [wid for (wid, _ts, _tt, _ov) in cand_raw]
            type_map = {
                r["id"]: r["type"]
                for r in db.execute(
                    text("SELECT id, type FROM wines WHERE id IN :ids"),
                    {"ids": tuple(cand_ids)},
                ).mappings().all()
            }

            # 동일 타입 강제(옵션): 최빈 타입만 유지
            if enforce_same_type and liked_counts_by_type:
                target_type = max(liked_counts_by_type.items(), key=lambda x: x[1])[0]
                cand_raw = [(wid, ts, tt, ov) for (wid, ts, tt, ov) in cand_raw if type_map.get(wid) == target_type]
                if not cand_raw:
                    self._last_quota_debug = {
                        "ensure_min1": ensure_min1,
                        "liked_counts_by_type": liked_counts_by_type,
                        "computed_quotas": {},
                        "note": "enforce_same_type filtered out all candidates",
                    }
                    return []

            # 점수 재계산(0~1) + 타입별 overlap 반영(가중 평균)
            def clamp01(x: float) -> float:
                return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)

            scored: List[Tuple[int, float, float, float, int, float, Optional[str]]] = []
            for (wid, ts_avg, tt_avg, ov) in cand_raw:
                t = type_map.get(wid)
                ts = clamp01(ts_avg)
                tt = clamp01(tt_avg)
                base = alpha * ts + (1.0 - alpha) * tt  # 0..1

                denom = max(1, liked_counts_by_type.get(t, 0))  # 해당 타입의 관심 개수
                overlap_ratio_type = min(1.0, ov / denom)

                s = clamp01((1.0 - overlap_weight) * base + overlap_weight * overlap_ratio_type)
                scored.append((wid, s, ts, tt, ov, overlap_ratio_type, t))

            # 전역 점수순
            scored.sort(key=lambda x: x[1], reverse=True)

            # 타입별 쿼터 계산
            quotas = self._compute_type_quotas(liked_counts_by_type, k=k, ensure_min1=ensure_min1)
            self._last_quota_debug = {
                "ensure_min1": ensure_min1,
                "liked_counts_by_type": liked_counts_by_type,
                "computed_quotas": quotas,
            }

            # MMR 적용 여부
            all_ids = [wid for (wid, *_rest) in scored]
            taste_vecs = self._fetch_taste_vectors(db, all_ids)
            if use_mmr and taste_vecs:
                picked_ids = self._mmr_select(scored, k, quotas, taste_vecs, mmr_lambda=mmr_lambda)
            else:
                # 쿼터에 맞춰 점수순 선발
                used_by_type: Dict[Optional[str], int] = {t: 0 for t in quotas.keys()}
                picked_ids: List[int] = []
                for (wid, s, ts, tt, ov, ov_ratio_t, t) in scored:
                    if t not in quotas:
                        continue
                    if used_by_type.get(t, 0) >= quotas[t]:
                        continue
                    picked_ids.append(wid)
                    used_by_type[t] = used_by_type.get(t, 0) + 1
                    if len(picked_ids) >= k:
                        break

                # 쿼터 미충족 시 전역 점수순으로 채우기(타입 무시)
                if len(picked_ids) < k:
                    used = set(picked_ids)
                    for (wid, *_r) in scored:
                        if wid in used:
                            continue
                        picked_ids.append(wid)
                        if len(picked_ids) >= k:
                            break

            # 응답 구성(모든 점수 0~1 보장, 보조 점수도 0~1 클램프)
            by_id = {wid: (wid, s, ts, tt, ov, ov_ratio_t, t) for (wid, s, ts, tt, ov, ov_ratio_t, t) in scored}
            out: List[Dict[str, Any]] = []
            for pid in picked_ids[:k]:
                wid, s, ts, tt, ov, ov_ratio_t, _t = by_id[pid]
                ts_c = None if ts is None else max(0.0, min(1.0, ts))
                tt_c = None if tt is None else max(0.0, min(1.0, tt))
                out.append({
                    "wine_id": wid,
                    "scores": {
                        "final_score": s,
                        **({"text_sim": ts_c} if ts_c is not None else {}),
                        **({"taste_sim": tt_c} if tt_c is not None else {}),
                        "overlap": ov,
                        "overlap_ratio_type": ov_ratio_t,
                    },
                    "summary": self._get_wine_summary_by_session(db, wid),
                })
            return out

    # ---------------------------
    # Public API
    # ---------------------------
    def recommend(
        self,
        liked_wine_ids: List[int],
        k: int = 10,
        use_mmr: bool = True,                 # 기본값: MMR 사용(중복 억제)
        enforce_same_type: bool = False,      # 최빈 타입으로만 제한하려면 True
        ensure_min1: bool = False,            # 다양성 보장보다 비율 우선이면 False 권장
        alpha: float = 0.6,                   # text_sim 가중치
        overlap_weight: float = 0.15,         # 공통 등장 비율 가중(0~0.3 권장)
        mmr_lambda: float = 0.7,              # MMR trade-off (관련성 vs 다양성)
    ) -> Dict[str, Any]:
        request_id = str(uuid.uuid4())

        liked_wine_ids = [int(x) for x in (liked_wine_ids or []) if isinstance(x, (int, np.integer))]
        if not liked_wine_ids:
            # 프론트에서 목록 페이지 이동 처리
            return {
                "request_id": request_id,
                "pool_size": 0,
                "items": [],
                "needs_likes": True,
                "message": "관심 와인을 등록해주세요",
            }

        items = self._content_neighbors_with_quotas(
            liked_wine_ids=liked_wine_ids,
            k=k,
            enforce_same_type=enforce_same_type,
            ensure_min1=ensure_min1,
            alpha=alpha,
            overlap_weight=overlap_weight,
            use_mmr=use_mmr,
            mmr_lambda=mmr_lambda,
        )

        return {
            "request_id": request_id,
            "pool_size": 0,
            "items": items,
            "needs_likes": False,
            # 디버그: 실제 배분 및 입력 분포 확인
            "debug": self._last_quota_debug,
        }

