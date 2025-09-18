"""
SQLAlchemy Models for Wine Database (MySQL)
- PK/FK: BIGINT UNSIGNED 통일
- ERD 기준 테이블/컬럼/관계 반영
"""
from sqlalchemy import (
    Column, Integer, Text, DateTime
)
from sqlalchemy.sql import func
from sqlalchemy.dialects.mysql import BIGINT, DECIMAL, VARCHAR

from app.database import Base


# ---------------------------
# 와인
# ---------------------------
class Wine(Base):
    __tablename__ = "wines"

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    name = Column(VARCHAR(100), nullable=False, index=True)         # 와인명
    vintage = Column(Integer, nullable=True)                        # 빈티지
    winery = Column(VARCHAR(100), nullable=False)                   # 와이너리
    country = Column(VARCHAR(50), nullable=False, index=True)       # 나라
    region = Column(VARCHAR(50), nullable=False)                    # 지역
    type = Column(VARCHAR(20), nullable=False, index=True)          # 타입
    price = Column(Integer, nullable=False, index=True)             # 가격 (ERD:int)
    img_url = Column(VARCHAR(2048), nullable=True)                  # 이미지 URL
    abv = Column(DECIMAL(4, 2), nullable=True)                      # 알코올 도수
    description = Column(Text, nullable=True)                       # 설명
    rating = Column(DECIMAL(3, 2), nullable=True)                   # 평점
    expert_rating = Column(DECIMAL(3, 1), nullable=True, index=True)    # 전문가 평점
    expert_rating_count = Column(Integer, nullable=True)                # 전문가 평점 수
    sweet = Column(Integer, nullable=False, index=True)     # 당도
    acidic = Column(Integer, nullable=False, index=True)    # 산도
    tannic = Column(Integer, nullable=False, index=True)    # 탄닌
    bold = Column(Integer, nullable=False, index=True)      # 무게감
    fizzy = Column(Integer, nullable=False)     # 탄산 강도
    notes = Column(Text, nullable=True)         # 향
    pairings = Column(Text, nullable=True)      # 페어링
    grapes = Column(Text, nullable=True)        # 포도 품종
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    def __repr__(self):
        return f"<Wine(id={self.id}, name='{self.name}', winery='{self.winery}')>"
