from sqlalchemy import Column
from sqlalchemy.dialects.mysql import BIGINT, BINARY, DATETIME
from app.database import Base

class WineLike(Base):
    __tablename__ = "wine_likes"
    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    user_uuid = Column(BINARY(16), nullable=False, index=True)  # ← 스키마에 맞춤
    wine_id = Column(BIGINT(unsigned=True), nullable=False, index=True)
    created_at = Column(DATETIME(fsp=6), nullable=False)
