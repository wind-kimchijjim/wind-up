import logging
from pathlib import Path

from app.database import get_db_context, create_tables
from app.services.recommenders.wine_neighbors_import_service import WineNeighborsImportService

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("wine-neighbors-import")

CSV_PATH = Path("app") / "wine_neighbors.csv"  # CSV 위치

def main():
    # 0) CSV 존재 확인
    if not CSV_PATH.exists():
        logger.error(f"CSV 파일을 찾을 수 없습니다: {CSV_PATH}")
        raise SystemExit(1)

    # 1) 테이블 생성/확인 (SQLAlchemy 모델 기반)
    #    - app/models/neighbors.py 내 Wine / WineNeighbor 정의를 기준으로 생성됩니다.
    logger.info("테이블 생성/확인 중...")
    create_tables()
    logger.info("테이블 생성/확인 완료")

    # 2) 임포트 실행 (배치 업서트)
    with get_db_context() as db:
        svc = WineNeighborsImportService(db, chunk_size=2000)
        result = svc.import_csv(CSV_PATH)

    logger.info(f"완료: 총 {result.total:,}행, 삽입≈{result.inserted:,}, 갱신≈{result.updated:,}")

if __name__ == "__main__":
    main()
