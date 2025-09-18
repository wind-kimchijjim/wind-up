import pandas as pd
import logging
import sys
import re
from pathlib import Path

from app.database import get_db_context, create_tables, drop_tables
from app.services.wine_import_service import WineImportService

PROJECT_ROOT = Path(__file__).resolve().parent.parent  # 루트
DEFAULT_CSV = PROJECT_ROOT / "app" / "processed_wine_data.csv"

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

"""
Data Import Script - 실행 스크립트 / 전처리 단계
"""

# 맛 축 디폴트 (type 기준) — taste 일부 축만 없을 때 그 축만 보충
DEFAULT_TASTE = {
    "Red":        {"sweet": 50, "acidic": 76, "tannic": 50, "bold": 75, "fizzy": 5},
    "White":      {"sweet": 90, "acidic": 58, "tannic": 57, "bold": 74, "fizzy": 5},
    "Rosé":       {"sweet": 90, "acidic": 56, "tannic": 30, "bold": 60, "fizzy": 5},
    "Sparkling":  {"sweet": 58, "acidic": 70, "tannic": 10, "bold": 64, "fizzy": 85},
    "Dessert":    {"sweet": 85, "acidic": 30, "tannic": 20, "bold": 77, "fizzy": 5},
    "Fortified":  {"sweet": 60, "acidic": 40, "tannic": 60, "bold": 80, "fizzy": 5},
}
ALLOWED_TYPES = set(DEFAULT_TASTE.keys())

# taste 문자열 파서 (순서 무관 / 좌우 라벨 무시 / %숫자만 추출)
_AXIS_KEYWORDS = {
    "sweet":  ("sweet",  ("sweet", "dry")),
    "acidic": ("acidic", ("acidic", "soft")),
    "tannic": ("tannic", ("tannic", "smooth")),
    "bold":   ("bold",   ("bold", "light")),
    "fizzy":  ("fizzy",  ("fizzy", "gentle")),
}
_NUM_RE = re.compile(r"(\d{1,3})\s*%")  # 0~100 정수 % 추출

def _normalize_hyphen(s: str) -> str:
    if not isinstance(s, str):
        return ""
    return s.replace("–", "-").replace("—", "-")

def _normalize_lower(s: str) -> str:
    return _normalize_hyphen(s).strip().lower()

def _which_axis(segment_norm: str) -> str | None:
    for axis, (col, keywords) in _AXIS_KEYWORDS.items():
        if any(kw in segment_norm for kw in keywords):
            return col
    return None

def _parse_taste_string(cell: str | None) -> dict:
    """
    예: "Light–Bold: Bold(64%); Smooth–Tannic: Tannic(59%); Dry–Sweet: Dry(9%); Soft–Acidic: Acidic(59%)"
    → {'bold': 64, 'tannic': 59, 'sweet': 9, 'acidic': 59}  # 존재하는 축만
    """
    result: dict[str, int] = {}
    if cell is None or (isinstance(cell, float) and pd.isna(cell)):
        return result

    segments = [seg for seg in str(cell).split(";") if str(seg).strip()]
    for seg in segments:
        seg_norm = _normalize_lower(seg)
        col = _which_axis(seg_norm)
        if not col:
            continue
        m = _NUM_RE.search(seg_norm)
        if not m:
            continue
        try:
            val = int(m.group(1))
            if 0 <= val <= 100:
                result[col] = val
        except Exception:
            pass
    return result

def _price_to_krw_int(price_str: str, rate: float = 1378.76) -> int:
    """
    "$13.95" → 13.95 * rate → 100원 단위 반올림 → int
    공백/결측은 0
    """
    if pd.isna(price_str) or str(price_str).strip() == "":
        return 0
    num = re.sub(r"[^0-9.]", "", str(price_str))
    if num == "":
        return 0
    krw = float(num) * rate
    return int(round(krw / 100.0) * 100)

def load_processed_wine_data(csv_path: str | Path = DEFAULT_CSV) -> pd.DataFrame:
    csv_path = Path(csv_path)
    if not csv_path.is_absolute():
        csv_path = PROJECT_ROOT / csv_path

    try:
        logger.info(f"CSV 파일 로드 시도: {csv_path} (enc=utf-8, sep=',')")
        df = pd.read_csv(csv_path, encoding="utf-8", sep=",")
        if df.shape[1] <= 1:
            logger.warning("쉼표 구분 실패 → 탭 구분 시도")
            df = pd.read_csv(csv_path, encoding="utf-8", sep="\t")
    except Exception as e:
        logger.error(f"CSV 로드 실패: {e}")
        raise

    # 컬럼명 정리
    df.columns = [c.strip().lstrip("\ufeff") for c in df.columns]

    # 결측치 확인
    missing_data = df.isnull().sum()
    if missing_data.any():
        logger.info(f"결측치 현황:\n{missing_data[missing_data > 0]}")

    return df

def transform_for_schema(df: pd.DataFrame) -> pd.DataFrame:
    """
    CSV → DB 스키마(wines 테이블) 컬럼으로 맞춤 변환
    - 필수 컬럼 결측/공백 행 삭제(name, winery, country, region, type, price)
    - price USD → KRW
    - 이미지 fallback 비우기
    - abv: "14%" → 14.0, 결측은 13.0
    - rating: 기본값 0
    - taste(문자열) → bold/sweet/acidic/tannic/fizzy (int, 0~100) — 없는 축만 type 기본값으로 보충
    - smell → notes(text)
    - pairing → pairings(text)
    - grapes(text)
    """
    df = df.copy()

    # 필수 컬럼 결측/공백 행 삭제
    required = ["name", "winery", "country", "region", "type", "price"]
    for col in required:
        if col not in df.columns:
            df[col] = pd.NA
        df[col] = df[col].apply(lambda x: x if not (isinstance(x, str) and x.strip() == "") else pd.NA)
    before_early = len(df)
    df = df.dropna(subset=required)
    if before_early - len(df) > 0:
        logger.warning(f"필수 컬럼 누락/공백으로 {before_early - len(df)}행 제거")

    # 컬럼 보장 (KeyError 방지)
    for col in ["description", "smell", "pairing", "grapes", "taste", "img_url", "abv", "rating", "rating_count", "vintage"]:
        if col not in df.columns:
            df[col] = pd.NA

    # 텍스트 정리
    for col in ["description", "smell", "pairing", "grapes"]:
        df[col] = df[col].fillna("").astype(str).str.strip()
    for col in ["name", "winery", "country", "region", "type"]:
        df[col] = df[col].astype(str).str.strip()

    # vintage (nullable)
    df["vintage"] = pd.to_numeric(df["vintage"], errors="coerce").astype("Int64")

    # 중복 제거: name + vintage + winery 기준
    before = len(df)
    df = df.drop_duplicates(subset=["name", "vintage", "winery"], keep="first")
    removed = before - len(df)
    if removed > 0:
        logger.warning(f"중복 {removed}행 제거됨 (name+vintage+winery 기준)")

    # price: USD → KRW int
    df["price"] = df["price"].apply(_price_to_krw_int).astype(int)  

    # 이미지 fallback 비우기
    if "img_url" in df.columns:
        df["img_url"] = df["img_url"].fillna("").astype(str).str.strip()
        df.loc[df["img_url"].str.contains(r"fallback_[1-6]\.png$", na=False), "img_url"] = ""

    # expert_rating / expert_rating_count
    df["expert_rating"] = pd.to_numeric(df["rating"], errors="coerce").fillna(0).astype(float)
    df["expert_rating_count"] = pd.to_numeric(df["rating_count"], errors="coerce").fillna(0).astype(int)

    # abv "14%" → 14.0 (결측 13.0)
    if "abv" in df.columns:
        df["abv"] = df["abv"].astype(str).str.replace("%", "", regex=False).str.strip()
        df["abv"] = pd.to_numeric(df["abv"], errors="coerce").fillna(13.0)
    else:
        df["abv"] = 13.0

    # taste 파싱
    parsed_list = df["taste"].apply(_parse_taste_string).tolist()
    wtypes = df["type"]

    def _pick_or_default(t: dict, wtype: str, key: str) -> int:
        if key in t and t[key] is not None:
            try:
                v = float(t[key])
                return max(0, min(100, int(round(v))))
            except Exception:
                pass
        defaults = DEFAULT_TASTE.get(wtype)
        if defaults:
            return defaults.get(key, 0)
        return 0

    df["bold"]   = [ _pick_or_default(t, typ, "bold")   for t, typ in zip(parsed_list, wtypes) ]
    df["sweet"]  = [ _pick_or_default(t, typ, "sweet")  for t, typ in zip(parsed_list, wtypes) ]
    df["acidic"] = [ _pick_or_default(t, typ, "acidic") for t, typ in zip(parsed_list, wtypes) ]
    df["tannic"] = [ _pick_or_default(t, typ, "tannic") for t, typ in zip(parsed_list, wtypes) ]
    df["fizzy"]  = [ _pick_or_default(t, typ, "fizzy")  for t, typ in zip(parsed_list, wtypes) ]

    # notes/pairings/grapes
    df["notes"] = df["smell"].fillna("").astype(str)
    df["pairings"] = df["pairing"].fillna("").astype(str)
    df["grapes"] = df["grapes"].fillna("").astype(str)

    # 열 순서(스키마 친화)
    preferred_order = [
        "name", "vintage", "winery", "country", "region",
        "type", "price", "img_url", "abv", "description",
        "rating", "expert_rating", "expert_rating_count",
        "sweet", "acidic", "tannic", "bold", "fizzy",
        "notes", "pairings", "grapes",
    ]
    ordered_cols = [c for c in preferred_order if c in df.columns] + [c for c in df.columns if c not in preferred_order]
    df = df[ordered_cols]

    return df

def validate_data(df: pd.DataFrame) -> bool:
    """
    데이터 유효성 검증
    
    Args:
        df: 검증할 DataFrame
        
    Returns:
        bool: 유효성 검증 결과
    """
    required_columns = [
        'name', 'winery', 'country', 'region', 'type', 'price' 
    ]
    
    # 필수 컬럼 존재 확인
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        logger.error(f"필수 컬럼 누락: {missing_columns}")
        return False
    
    # 필수 컬럼 결측/공백
    for col in required_columns:
        s = df[col]
        null_like = s.isna() | (s.astype(str).str.strip() == "")
        if null_like.any():
            cnt = int(null_like.sum())
            logger.error(f"필수 컬럼 '{col}'에 결측/공백 {cnt}개 존재")
            bad_idx = s[null_like].index[:5].tolist()
            logger.error(f"  예시 인덱스: {bad_idx}")
            return False

    # type 허용값
    invalid_type = ~df["type"].isin(ALLOWED_TYPES)
    if invalid_type.any():
        cnt = int(invalid_type.sum())
        logger.error(f"허용되지 않은 type {cnt}개 존재 (허용: {sorted(ALLOWED_TYPES)})")
        sample = df.loc[invalid_type, ["name", "type"]].head(5)
        logger.error(f"  예시:\n{sample}")
        return False
    
    # price 숫자/음수
    price_num = pd.to_numeric(df["price"], errors="coerce")
    if price_num.isna().any():
        cnt = int(price_num.isna().sum())
        logger.error(f"price에 숫자가 아닌 값 {cnt}개 존재")
        sample_idx = price_num[price_num.isna()].index[:5]
        sample = df.loc[sample_idx, ["name", "price"]]
        logger.error(f"  예시:\n{sample}")
        return False
    if (price_num < 0).any():
        cnt = int((price_num < 0).sum())
        logger.error(f"price에 음수 값 {cnt}개 존재")
        sample_idx = (price_num < 0)[(price_num < 0)].index[:5]
        sample = df.loc[sample_idx, ["name", "price"]]
        logger.error(f"  예시:\n{sample}")
        return False

    # rating 숫자/범위 (없으면 0 간주)
    if "rating" in df.columns:
        rating_num = pd.to_numeric(df["rating"], errors="coerce").fillna(0.0)
    else:
        rating_num = pd.Series([0.0] * len(df), index=df.index)

    out_of_range = (rating_num < 0) | (rating_num > 5)
    if out_of_range.any():
        cnt = int(out_of_range.sum())
        logger.error(f"rating이 0~5 범위를 벗어난 항목 {cnt}개 존재")
        sample = df.loc[out_of_range, ["name", "rating"]].head(5)
        logger.error(f"  예시:\n{sample}")
        return False

    # 가격 음수 확인
    if df['price'].min() < 0:
        logger.error("가격에 음수값 존재")
        return False
    
    logger.info("데이터 유효성 검증 통과")
    return True

def main(csv_path: str = 'processed_wine_data.csv'):
    """
    메인 데이터 가져오기 함수
    
    Args:
        csv_path: CSV 파일 경로
    """
    try:
        logger.info("=" * 60)
        logger.info("🍷 와인 데이터 가져오기 시작")
        logger.info("=" * 60)
        
        # 1. 테이블 생성/확인
        logger.info("1. 데이터베이스 테이블 생성/확인 중...")
        create_tables()
        logger.info("✅ 테이블 생성/확인 완료")
        
        # 2. CSV 파일 로드
        logger.info("2. CSV 파일 로드 중...")
        raw_df = load_processed_wine_data(csv_path)
        logger.info(f"✅ CSV 로드 완료: {len(raw_df):,}행")
        
        # 3. 스키마에 맞게 변환
        logger.info("3. 스키마 변환 중(_taste_data 매핑, 텍스트/숫자형 보정)...")
        df = transform_for_schema(raw_df)
        logger.info("✅ 변환 완료")

        # 4. 데이터 유효성 검증
        logger.info("4. 데이터 유효성 검증 중...")
        if not validate_data(df):
            logger.error("❌ 데이터 유효성 검증 실패")
            return False
        logger.info("✅ 데이터 유효성 검증 통과")
        
        # 5. 데이터베이스에 삽입
        logger.info("5. 데이터베이스 삽입 시작...")
        with get_db_context() as db:
            import_service = WineImportService(db)
            result = import_service.import_wine_data(df)
        
        # 6. 결과 출력
        logger.info("=" * 60)
        logger.info("🎉 데이터 가져오기 완료!")
        logger.info("=" * 60)
        logger.info(f"총 처리: {result.total:,}행")
        logger.info(f"성공: {result.imported:,}개")
        logger.info(f"실패: {result.errors:,}개")
        logger.info(f"성공률: {(result.imported/result.total*100):.1f}%")
        
        # 7. 최종 통계
        logger.info("\n📊 최종 데이터베이스 통계:")
        with get_db_context() as db:
            stats = WineImportService(db).get_import_stats()
            logger.info(f"와인: {stats.wines:,}개")

            logger.info("\n🍷 와인 타입별 분포:")
            for type_stat in stats.by_type:
                logger.info(
                    f"  {type_stat['type']}: {type_stat['count']:,}개 "
                    f"(평균가격: {type_stat['avg_price']:,.0f}원, 평균평점: {type_stat['avg_rating']:.2f})"
                )

        return True
        
    except Exception as e:
        logger.error(f"❌ 데이터 가져오기 실패: {e}")
        import traceback
        traceback.print_exc()
        return False

def quick_import(csv_path: str = 'processed_wine_data.csv'):
    """
    빠른 가져오기 (로그 최소화)
    
    Args:
        csv_path: CSV 파일 경로
    """
    logging.getLogger().setLevel(logging.WARNING)  # 로그 레벨 높임
    
    try:
        create_tables()
        df = load_processed_wine_data(csv_path)
        df = transform_for_schema(df)
        if not validate_data(df):
            print("가져오기 실패: 유효성 검증 실패")
            return False
        
        with get_db_context() as db:
            import_service = WineImportService(db)
            result = import_service.import_wine_data(df)
        
        print(f"가져오기 완료: 성공 {result.imported}개, 실패 {result.errors}개")
        return True
        
    except Exception as e:
        print(f"가져오기 실패: {e}")
        return False

def check_existing_data():
    """
    기존 데이터 확인
    """
    try:
        with get_db_context() as db:
            stats = WineImportService(db).get_import_stats()
            
            print("=" * 50)
            print("📊 현재 데이터베이스 현황")
            print("=" * 50)
            print(f"와인: {stats.wines:,}개")
            
            if stats.by_type:
                print("\n🍷 와인 타입별 분포:")
                for type_stat in stats.by_type:
                    print(f"  {type_stat['type']}: {type_stat['count']:,}개")
            
            return stats.wines > 0
            
    except Exception as e:
        print(f"데이터 확인 실패: {e}")
        return False
    
def clear_all_data():
    """
    모든 데이터 삭제 (주의!)
    """
    confirmation = input("⚠️  모든 데이터를 삭제하시겠습니까? (yes/no): ")
    if confirmation.lower() != 'yes':
        print("취소되었습니다.")
        return False

    try:
        drop_tables()      # ← uses the top-level import
        create_tables()
        print("✅ 모든 데이터가 삭제되고 테이블이 재생성되었습니다.")
        return True
    except Exception as e:
        print(f"❌ 데이터 삭제 실패: {e}")
        return False

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="와인 데이터 가져오기 도구")
    parser.add_argument("action", choices=["import", "quick", "check", "clear"], help="실행할 작업")
    parser.add_argument("--csv", default=str(DEFAULT_CSV), help="CSV 파일 경로")
    
    args = parser.parse_args()
    
    if args.action == "import":
        success = main(args.csv)
        sys.exit(0 if success else 1)
        
    elif args.action == "quick":
        success = quick_import(args.csv)
        sys.exit(0 if success else 1)
        
    elif args.action == "check":
        has_data = check_existing_data()
        sys.exit(0 if has_data else 1)
        
    elif args.action == "clear":
        success = clear_all_data()
        sys.exit(0 if success else 1)
