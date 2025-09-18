import pandas as pd
import logging
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.wine import Wine
from app.schemas.wine import WineImportStats, WineImportResult

logger = logging.getLogger(__name__)

"""
Wine Import Service - 비즈니스 로직 / DB 저장 단계
"""

class WineImportService:
    
    def __init__(self, db: Session):
        self.db = db

    def import_wine_data(self, df: pd.DataFrame) -> WineImportResult:
        """와인 데이터를 SQLAlchemy로 가져오기"""
        
        try:
            total_rows = len(df)
            imported_count = 0
            error_count = 0
            
            logger.info(f"총 {total_rows}개 와인 데이터 가져오기 시작")
            
            for idx, row in df.iterrows():
                try:
                    # 메인 와인 객체 생성
                    wine = Wine(
                        name=str(row["name"]),
                        vintage=int(row["vintage"]) if pd.notna(row["vintage"]) else None,
                        winery=str(row["winery"]),
                        country=str(row["country"]),
                        region=str(row["region"]),
                        type=str(row["type"]),
                        price=int(row["price"]),  # KRW, int 확정
                        img_url=(row["img_url"] if str(row["img_url"]).strip() else None),
                        abv=float(row["abv"]),
                        description=str(row.get("description", "") or ""),
                        rating=0,
                        expert_rating=float(row["expert_rating"]) if "expert_rating" in row and pd.notna(row["expert_rating"]) else None,
                        expert_rating_count=int(row["expert_rating_count"]) if "expert_rating_count" in row and pd.notna(row["expert_rating_count"]) else 0,
                        sweet=int(row["sweet"]),
                        acidic=int(row["acidic"]),
                        tannic=int(row["tannic"]),
                        bold=int(row["bold"]),
                        fizzy=int(row["fizzy"]),
                        notes=str(row.get("notes", "") or ""),
                        pairings=str(row.get("pairings", "") or ""),
                        grapes=str(row.get("grapes", "") or ""),
                    )
                    
                    self.db.add(wine)
                    imported_count += 1
                    
                except Exception as e:
                    error_count += 1
                    logger.error(f"와인 {idx+1} 가져오기 실패: {e}")
                    # logger.error(f"데이터: {dict(row)}")
                    # 개별 와인 실패해도 계속 진행
                    self.db.rollback()
                    continue
                
                # 진행상황 출력 및 중간 커밋
                if (idx + 1) % 100 == 0:
                    try:
                        self.db.commit()
                        logger.info(f"진행상황: {idx + 1}/{total_rows} ({(idx+1)/total_rows*100:.1f}%) - 성공: {imported_count}, 실패: {error_count}")
                    except Exception as commit_error:
                        logger.error(f"중간 커밋 실패: {commit_error}")
                        self.db.rollback()
            
            # 최종 커밋
            try:
                self.db.commit()
            except Exception as commit_error:
                logger.error(f"최종 커밋 실패: {commit_error}")
                self.db.rollback()

            logger.info(f"데이터 가져오기 완료: 성공 {imported_count}개, 실패 {error_count}개")
            
            return WineImportResult(
                total=total_rows,
                imported=imported_count,
                errors=error_count,
                message=f"성공: {imported_count}개, 실패: {error_count}개"
            )
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"데이터 가져오기 중 전체 오류: {e}")
            raise e

    def get_import_stats(self) -> WineImportStats:
        total = self.db.query(Wine).count()
        type_stats = (
            self.db.query(
                Wine.type,
                func.count(Wine.id).label("count"),
                func.avg(Wine.price).label("avg_price"),
                func.avg(Wine.rating).label("avg_rating"),
            )
            .group_by(Wine.type)
            .all()
        )

        return WineImportStats(
            wines=total,
            by_type=[
                {
                    "type": t.type,
                    "count": int(t.count or 0),
                    "avg_price": float(t.avg_price or 0),
                    "avg_rating": float(t.avg_rating or 0),
                }
                for t in type_stats
            ],
        )