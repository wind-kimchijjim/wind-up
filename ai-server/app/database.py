"""
Database configuration and session management
"""
from typing import Generator
from contextlib import contextmanager
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, declarative_base
import os

# 1) .env 로드 (프로젝트 루트의 .env)
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env", override=False)

# 2) 환경변수 읽기
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")

# 3) DB URL 구성
if DB_PASSWORD:
    DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
else:
    DATABASE_URL = f"mysql+pymysql://{DB_USER}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

print(f"🔌 데이터베이스 연결: {DB_USER}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

# 4) 엔진/세션/Base
engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
    pool_recycle=300,
    future=True,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 5) FastAPI 의존성용 세션
def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 6) with 컨텍스트용 세션
@contextmanager
def get_db_context():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- 내부 유틸: 모델 강제 임포트 (create_all/drop_all 전에 반드시 호출) ---
def _import_models() -> None:
    # 테이블 정의 모듈을 반드시 import하여 Base.metadata에 등록
    import app.models.neighbor  # noqa: F401

# 7) 테이블 관리 유틸
def create_tables():
    _import_models()
    Base.metadata.create_all(bind=engine)

def drop_tables():
    _import_models()
    Base.metadata.drop_all(bind=engine)
