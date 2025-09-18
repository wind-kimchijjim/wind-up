"""
Data Import Script - 전처리된 CSV 데이터를 데이터베이스에 삽입
"""
import pandas as pd
import logging
import sys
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

def load_processed_wine_data(csv_path: str | Path = DEFAULT_CSV) -> pd.DataFrame:
    csv_path = Path(csv_path)
    if not csv_path.is_absolute():
        csv_path = PROJECT_ROOT / csv_path

    # 인코딩 후보들 (유럽 문자 포함 가능)
    encodings = ["utf-8", "utf-8-sig", "cp1252", "latin1"]

    last_err = None
    df = None
    for enc in encodings:
        # 쉼표 구분을 먼저 시도 (가장 일반적)
        try:
            logger.info(f"CSV 파일 로드 시도: {csv_path} (enc={enc}, sep=','))")
            df = pd.read_csv(csv_path, encoding=enc, sep=',')
            if df.shape[1] > 1:
                logger.info(f"CSV 로드 완료 (쉼표 구분): {len(df)}행, {len(df.columns)}열")
                break  # 성공
            df = None # 컬럼이 하나뿐이면 실패로 간주
        except Exception as e:
            logger.warning(f"쉼표 구분 실패 (enc={enc}): {e}")
            df = None

        # 쉼표 구분이 실패하면 탭 구분 시도
        if df is None:
            try:
                logger.info(f"CSV 파일 로드 시도: {csv_path} (enc={enc}, sep='\t')")
                df = pd.read_csv(csv_path, sep='\t', encoding=enc)
                if df.shape[1] > 1:
                    logger.info(f"CSV 로드 완료 (탭 구분): {len(df)}행, {len(df.columns)}열")
                    break # 성공
                df = None
            except Exception as e:
                logger.warning(f"탭 구분 실패 (enc={enc}): {e}")
                last_err = e
                df = None
        
        if df is not None:
            break

    if df is None:
        logger.error(f"CSV 로드 실패 (마지막 에러: {last_err})")
        raise ValueError(f"모든 방법으로 CSV 로드에 실패했습니다: {csv_path}")
    
    # 컬럼명 정리
    df.columns = [c.strip().lstrip("\ufeff") for c in df.columns]

    # 데이터 기본 정보 출력
    logger.info(f"컬럼: {list(df.columns)}")
    logger.info(f"데이터 타입:\n{df.dtypes}")

    # 결측치 확인
    missing_data = df.isnull().sum()
    if missing_data.any():
        logger.info(f"결측치 현황:\n{missing_data[missing_data > 0]}")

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
        'name', 'country', 'region', 'winery', 'price', 'rating', 'type'
    ]
    
    # 필수 컬럼 존재 확인
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        logger.error(f"필수 컬럼 누락: {missing_columns}")
        return False
    
    # 'price' 컬럼을 숫자로 변환하고, 변환할 수 없는 값을 찾습니다.
    original_prices = df['price'].copy()
    df['price'] = pd.to_numeric(df['price'], errors='coerce')
    invalid_prices = df[df['price'].isnull() & original_prices.notnull()]
    if not invalid_prices.empty:
        logger.error(f"가격(price) 컬럼에 숫자가 아닌 값이 포함되어 있습니다. ({len(invalid_prices)}개)")
        for index, row in invalid_prices.head().iterrows():
            logger.error(f"  - 행 인덱스 {index}: name='{row['name']}', price='{original_prices.loc[index]}'")
        return False

    # 'rating' 컬럼을 숫자로 변환
    original_ratings = df['rating'].copy()
    df['rating'] = pd.to_numeric(df['rating'], errors='coerce')
    invalid_ratings = df[df['rating'].isnull() & original_ratings.notnull()]
    if not invalid_ratings.empty:
        logger.error(f"평점(rating) 컬럼에 숫자가 아닌 값이 포함되어 있습니다. ({len(invalid_ratings)}개)")
        for index, row in invalid_ratings.head().iterrows():
            logger.error(f"  - 행 인덱스 {index}: name='{row['name']}', rating='{original_ratings.loc[index]}'")
        return False

    # 평점 범위 검증 (0-5) 및 자동 수정
    out_of_range_ratings = df[~df['rating'].between(0, 5) & df['rating'].notnull()]
    if not out_of_range_ratings.empty:
        logger.warning(f"평점(rating)이 0-5 범위를 벗어난 {len(out_of_range_ratings)}개의 데이터를 발견했습니다. 해당 평점을 null로 자동 수정합니다.")
        for index, row in out_of_range_ratings.head().iterrows():
            logger.warning(f"  - 행 인덱스 {index}: name='{row['name']}', rating='{row['rating']}' -> null")
        
        # 범위를 벗어난 평점을 NaN으로 설정
        df.loc[~df['rating'].between(0, 5), 'rating'] = pd.NA

    # 필수 데이터 존재 확인 (NaN 값)
    for col in required_columns:
        null_count = df[col].isnull().sum()
        if null_count > 0:
            logger.warning(f"{col} 컬럼에 {null_count}개의 결측치 존재")
    
    # 데이터 범위 검증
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
        df = load_processed_wine_data(csv_path)
        logger.info(f"✅ CSV 로드 완료: {len(df):,}행")
        
        # 3. 데이터 유효성 검증
        logger.info("3. 데이터 유효성 검증 중...")
        if not validate_data(df):
            logger.error("❌ 데이터 유효성 검증 실패")
            return False
        logger.info("✅ 데이터 유효성 검증 통과")
        
        # 4. 데이터베이스에 삽입
        logger.info("4. 데이터베이스 삽입 시작...")
        with get_db_context() as db:
            import_service = WineImportService(db)
            result = import_service.import_wine_data(df)
        
        # 5. 결과 출력
        logger.info("=" * 60)
        logger.info("🎉 데이터 가져오기 완료!")
        logger.info("=" * 60)
        logger.info(f"총 처리: {result.total:,}행")
        logger.info(f"성공: {result.imported:,}개")
        logger.info(f"실패: {result.errors:,}개")
        logger.info(f"성공률: {(result.imported/result.total*100):.1f}%")
        
        # 6. 최종 통계
        logger.info("\n📊 최종 데이터베이스 통계:")
        with get_db_context() as db:
            stats = WineImportService(db).get_import_stats()
            logger.info(f"와인: {stats.wines:,}개")
            logger.info(f"맛 프로필: {stats.taste_profiles:,}개")
            logger.info(f"포도 품종: {stats.grape_varieties:,}개")
            logger.info(f"음식: {stats.foods:,}개")
            logger.info(f"와인 노트: {stats.wine_notes:,}개")
            logger.info(f"페어링: {stats.pairings:,}개")
            
            logger.info("\n🍷 와인 타입별 분포:")
            for type_stat in stats.by_type:
                logger.info(f"  {type_stat['type']}: {type_stat['count']:,}개 "
                           f"(평균가격: {type_stat['avg_price']:,.0f}원, "
                           f"평균평점: {type_stat['avg_rating']:.2f})")
        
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
        df = pd.read_csv(csv_path, sep='\t') if csv_path.endswith('.tsv') else pd.read_csv(csv_path)
        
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
            print(f"맛 프로필: {stats.taste_profiles:,}개")
            print(f"포도 품종: {stats.grape_varieties:,}개")
            print(f"음식: {stats.foods:,}개")
            print(f"와인 노트: {stats.wine_notes:,}개")
            print(f"페어링: {stats.pairings:,}개")
            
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
    parser.add_argument("action", choices=["import", "quick", "check", "clear"], 
                       help="실행할 작업")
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
