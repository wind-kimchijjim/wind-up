"""
SQLAlchemy Models (MySQL) — wine_neighbors only
- BIGINT UNSIGNED 일관 적용
- wine_neighbors: (wine_id, neighbor_wine_id) 복합 PK
- FK: wine_neighbors.wine_id -> wines.id, neighbor_wine_id -> wines.id
- Wine 모델은 models/wine.py에 존재하므로 여기서는 정의하지 않음
"""

from sqlalchemy import (
    Column, ForeignKeyConstraint, Index
)
from sqlalchemy.dialects.mysql import BIGINT, DECIMAL
from sqlalchemy.orm import relationship

from app.database import Base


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
        Index("ix_wine_neighbors_wine_score", "wine_id", "final_score"),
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

    # 메타 (rank 제거)
    final_score = Column(DECIMAL(6, 4), nullable=False)
    # 유사도는 없을 수도 있으니 NULL 허용(임포터에서 None 들어올 수 있음)
    text_sim = Column(DECIMAL(6, 4), nullable=True)
    taste_sim = Column(DECIMAL(6, 4), nullable=True)

    # -------------------------
    # Relationships
    # -------------------------
    # Wine 모델은 models/wine.py에 정의되어 있으므로 여기서는 문자열 참조 + backref 사용
    # - base_wine: 내가 기준이 되어 이웃들을 가리키는 행들
    #   -> Wine.neighbors 로 역참조 컬렉션 생성
    base_wine = relationship(
        "Wine",
        foreign_keys=[wine_id],
        backref="neighbors",
    )
    # - neighbor_wine: 내가 '이웃으로 추천된' 입장에서 역참조되는 행들
    #   -> Wine.reverse_neighbors 로 역참조 컬렉션 생성
    neighbor_wine = relationship(
        "Wine",
        foreign_keys=[neighbor_wine_id],
        backref="reverse_neighbors",
    )

    def __repr__(self):
        return (
            f"<WineNeighbor(wine_id={self.wine_id}, "
            f"neighbor_id={self.neighbor_wine_id}, "
            f"score={self.final_score})>"
        )
