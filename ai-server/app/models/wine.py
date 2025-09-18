"""
SQLAlchemy Models for Wine Database (MySQL)
- PK/FK: BIGINT UNSIGNED 통일
- ERD 기준 테이블/컬럼/관계 반영
"""
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, ForeignKey, UniqueConstraint
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.mysql import BIGINT, DECIMAL, VARCHAR

from app.database import Base


# ---------------------------
# 1) 메인: 와인
# ---------------------------
class Wine(Base):
    __tablename__ = "wines"

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    name = Column(VARCHAR(100), nullable=False, index=True)         # 와인명
    vintage = Column(Integer, nullable=True)                         # 빈티지
    winery = Column(VARCHAR(100), nullable=False, index=True)        # 와이너리
    country = Column(VARCHAR(50), nullable=False, index=True)        # 나라
    region = Column(VARCHAR(50), nullable=False, index=True)         # 지역
    price = Column(Integer, nullable=False)                          # 가격 (ERD:int)
    img_url = Column(VARCHAR(200), nullable=True)                    # 이미지 URL
    abv = Column(DECIMAL(4, 2), nullable=True)                      # 알코올 도수
    type = Column(VARCHAR(20), nullable=False, index=True)           # 타입
    description = Column(Text, nullable=True)                        # 설명
    rating = Column(DECIMAL(3, 2), nullable=True)                  # 평점
    expert_rating = Column(DECIMAL(3, 1), nullable=True)            # 전문가 평점
    expert_rating_count = Column(Integer, nullable=True)             # 전문가 평점 수
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    # 관계
    taste_profile = relationship(
        "TasteProfile",
        back_populates="wine",
        uselist=False,
        cascade="all, delete-orphan",
    )
    wine_notes = relationship(  # 와인-향 (조인 테이블)
        "WineNote",
        back_populates="wine",
        cascade="all, delete-orphan",
    )
    pairings = relationship(
        "Pairing",
        back_populates="wine",
        cascade="all, delete-orphan",
    )
    grape_varieties = relationship(  # 와인-포도품종 (조인 테이블)
        "WineGrapeVariety",
        back_populates="wine",
        cascade="all, delete-orphan",
    )

    def __repr__(self):
        return f"<Wine(id={self.id}, name='{self.name}', winery='{self.winery}')>"


# ---------------------------
# 2) 맛 프로필 (1:1)
# ---------------------------
class TasteProfile(Base):
    __tablename__ = "taste_profiles"

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    wine_id = Column(
        BIGINT(unsigned=True),
        ForeignKey("wines.id"),
        nullable=False,
        unique=True,  # 1:1 보장
    )
    # ERD: bold/tannic/sweet/acidic/fizzy (int)
    bold = Column(Integer, nullable=False)     # 무게감
    tannic = Column(Integer, nullable=False)   # 탄닌
    sweet = Column(Integer, nullable=False)    # 당도
    acidic = Column(Integer, nullable=False)   # 산도
    fizzy = Column(Integer, nullable=False)    # 탄산 강도

    wine = relationship("Wine", back_populates="taste_profile")

    def __repr__(self):
        return f"<TasteProfile(wine_id={self.wine_id})>"


# ---------------------------
# 3) 포도 품종 (마스터)
# ---------------------------
class GrapeVariety(Base):
    __tablename__ = "grape_varieties"

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    name = Column(VARCHAR(50), nullable=False, unique=True, index=True)

    wines = relationship("WineGrapeVariety", back_populates="grape_variety")

    def __repr__(self):
        return f"<GrapeVariety(id={self.id}, name='{self.name}')>"


# ---------------------------
# 4) 와인-포도 품종 (조인 테이블)
#    (ERD의 '포도 품종' 박스 역할)
# ---------------------------
class WineGrapeVariety(Base):
    __tablename__ = "포도_품종"  # 그대로 사용 (MySQL utf8mb4 필수)

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    wine_id = Column(
        BIGINT(unsigned=True),
        ForeignKey("wines.id"),
        nullable=False,
    )
    grape_varieties_id = Column(
        BIGINT(unsigned=True),
        ForeignKey("grape_varieties.id"),
        nullable=False,
    )
    percent = Column(Integer, nullable=False)

    wine = relationship("Wine", back_populates="grape_varieties")
    grape_variety = relationship("GrapeVariety", back_populates="wines")

    __table_args__ = (
        UniqueConstraint("wine_id", "grape_varieties_id", name="unique_wine_grape"),
    )

    def __repr__(self):
        return (
            f"<WineGrapeVariety(wine_id={self.wine_id}, "
            f"grape_id={self.grape_varieties_id}, percent={self.percent})>"
        )


# ---------------------------
# 5) 음식 (마스터)
# ---------------------------
class Food(Base):
    __tablename__ = "foods"

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    name = Column(VARCHAR(50), nullable=False, unique=True, index=True)

    pairings = relationship("Pairing", back_populates="food", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Food(id={self.id}, name='{self.name}')>"


# ---------------------------
# 6) 와인-음식 페어링 (조인 테이블)
# ---------------------------
class Pairing(Base):
    __tablename__ = "pairings"

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    wine_id = Column(BIGINT(unsigned=True), ForeignKey("wines.id"), nullable=False)
    food_id = Column(BIGINT(unsigned=True), ForeignKey("foods.id"), nullable=False)

    wine = relationship("Wine", back_populates="pairings")
    food = relationship("Food", back_populates="pairings")

    __table_args__ = (UniqueConstraint("wine_id", "food_id", name="unique_wine_food"),)

    def __repr__(self):
        return f"<Pairing(wine_id={self.wine_id}, food_id={self.food_id})>"


# ---------------------------
# 7) 향 (노트) 마스터
# ---------------------------
class Note(Base):
    __tablename__ = "notes"

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    aroma = Column(VARCHAR(100), nullable=False, unique=True, index=True)

    wine_notes = relationship("WineNote", back_populates="note", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Note(id={self.id}, aroma='{self.aroma}')>"


# ---------------------------
# 8) 와인-향 (조인 테이블)
#    (ERD의 '와인-향' 박스)
# ---------------------------
class WineNote(Base):
    __tablename__ = "wine_notes"

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    note_id = Column(BIGINT(unsigned=True), ForeignKey("notes.id"), nullable=False)
    wine_id = Column(BIGINT(unsigned=True), ForeignKey("wines.id"), nullable=False)
    mention_cnt = Column(Integer, nullable=False, default=0)  # 언급 수
    created_at = Column(DateTime, default=func.now(), nullable=False)

    wine = relationship("Wine", back_populates="wine_notes")
    note = relationship("Note", back_populates="wine_notes")

    __table_args__ = (
        UniqueConstraint("wine_id", "note_id", name="unique_wine_note"),
    )

    def __repr__(self):
        return f"<WineNote(wine_id={self.wine_id}, note_id={self.note_id}, cnt={self.mention_cnt})>"
