import os
import pandas as pd
from sqlalchemy import create_engine

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")

OUT_PATH = "app/wines.csv" 

engine = create_engine(
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4",
    pool_pre_ping=True,
)

# 전체 건수 확인
with engine.connect() as conn:
    cnt = pd.read_sql_query("SELECT COUNT(*) AS cnt FROM wines", conn)["cnt"][0]
    print("총 레코드 수:", cnt)

# 대용량 안전: chunk 단위로 CSV 기록 (헤더는 첫 chunk에만)
first = True
with engine.connect() as conn:
    for chunk in pd.read_sql_query("SELECT * FROM wines", conn, chunksize=10000):
        chunk.to_csv(
            OUT_PATH,
            index=False,
            encoding="utf-8-sig",
            mode="w" if first else "a",
            header=first,
        )
        first = False

print(f"완료: {OUT_PATH} 생성 (utf-8-sig, 헤더 1회)")
