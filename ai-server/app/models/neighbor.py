"""
SQLAlchemy Models (MySQL) — wines & wine_neighbors
- BIGINT UNSIGNED 일관 적용
- wine_neighbors: (wine_id, neighbor_wine_id) 복합 PK
- FK: wine_neighbors.wine_id -> wines.id, neighbor_wine_id -> wines.id
- 양방향 relationship(back_populates) 구성
"""

from sqlalchemy import (
    Column, Integer, Text, DateTime, ForeignKeyConstraint, Index
)
from sqlalchemy.dialects.mysql import BIGINT, DECIMAL, VARCHAR
from sqlalchemy.orm import relationship

from app.database import Base


# =========================
# Wines (Parent)
# =========================
class Wine(Base):
    __tablename__ = "wines"
    __table_args__ = {
        "mysql_engine": "InnoDB",
        "mysql_charset": "utf8mb4",
        "mysql_collate": "utf8mb4_0900_ai_ci",
    }

    # PK
    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)

    # 주요 속성 (필요 필드만 발췌 — 스키마에 맞춰 확장 가능)
    name = Column(VARCHAR(100), nullable=False)
    vintage = Column(Integer, nullable=True)
    winery = Column(VARCHAR(100), nullable=True)
    country = Column(VARCHAR(50), nullable=True)
    region = Column(VARCHAR(50), nullable=True)
    type = Column(VARCHAR(30), nullable=True)
    price = Column(Integer, nullable=True)
    img_url = Column(VARCHAR(200), nullable=True)
    abv = Column(DECIMAL(4, 1), nullable=True)

    description = Column(Text, nullable=True)
    rating = Column(DECIMAL(3, 2), nullable=True)
    expert_rating = Column(DECIMAL(3, 2), nullable=True)
    expert_rating_count = Column(Integer, nullable=True)

    sweet = Column(Integer, nullable=True)
    acidic = Column(Integer, nullable=True)
    tannic = Column(Integer, nullable=True)
    bold = Column(Integer, nullable=True)
    fizzy = Column(Integer, nullable=True)

    notes = Column(Text, nullable=True)
    pairings = Column(Text, nullable=True)
    grapes = Column(Text, nullable=True)

    created_at = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, nullable=True)

    # -------------------------
    # Relationships
    # -------------------------
    # 내가 기준이 되어 이웃들을 가리키는 행들
    neighbors = relationship(
        "WineNeighbor",
        back_populates="base_wine",
        foreign_keys="[WineNeighbor.wine_id]",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # 내가 '이웃으로 추천된' 입장에서 역참조되는 행들
    reverse_neighbors = relationship(
        "WineNeighbor",
        back_populates="neighbor_wine",
        foreign_keys="[WineNeighbor.neighbor_wine_id]",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    def __repr__(self):
        return f"<Wine(id={self.id}, name={self.name!r}, vintage={self.vintage})>"


# =========================
# Wine Neighbors (Edge)
# =========================
class WineNeighbor(Base):
    __tablename__ = "wine_neighbors"
    __table_args__ = (
        # FK 제약 (InnoDB)
        ForeignKeyConstraint(
            ["wine_id"], ["wines.id"], name="fk_wine_neighbors_wine_id",
            ondelete="CASCADE", onupdate="CASCADE"
        ),
        ForeignKeyConstraint(
            ["neighbor_wine_id"], ["wines.id"], name="fk_wine_neighbors_neighbor_id",
            ondelete="CASCADE", onupdate="CASCADE"
        ),
        # 조회 최적화 인덱스
        Index("ix_wine_neighbors_wine_rank", "wine_id", "rank"),
        Index("ix_wine_neighbors_neighbor", "neighbor_wine_id"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_0900_ai_ci",
        },
    )

    # 복합 PK (기준 와인 + 이웃 와인)
    wine_id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=False)
    neighbor_wine_id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=False)

    # 메타
    rank = Column(Integer, nullable=False)
    final_score = Column(DECIMAL(6, 4), nullable=False)
    text_sim = Column(DECIMAL(6, 4), nullable=False)
    taste_sim = Column(DECIMAL(6, 4), nullable=False)

    # -------------------------
    # Relationships
    # -------------------------
    base_wine = relationship(
        "Wine",
        back_populates="neighbors",
        foreign_keys=[wine_id],
    )
    neighbor_wine = relationship(
        "Wine",
        back_populates="reverse_neighbors",
        foreign_keys=[neighbor_wine_id],
    )

    def __repr__(self):
        return (
            f"<WineNeighbor(wine_id={self.wine_id}, neighbor_id={self.neighbor_wine_id}, "
            f"rank={self.rank}, score={self.final_score})>"
        )
