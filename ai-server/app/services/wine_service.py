 

# import pandas as pd
# import re
# import html
# import ast
# from typing import List, Dict, Optional, Tuple
# import logging
# from sqlalchemy.orm import Session, joinedload
# from sqlalchemy import func, and_, or_, desc, asc
# from sqlalchemy.exc import IntegrityError

# from models.wine import Wine, TasteProfile, GrapeVariety, WineGrapeVariety, Food, Pairing, WineNote
# from schemas.wine import (
#     WineCreate, WineUpdate, WineSearchParams, WineSortParams,
#     WineImportStats, WineImportResult, PaginatedWineResponse, WineStats
# )

# logger = logging.getLogger(__name__)

# """
# Wine Service - Business Logic Layer
# """

# class WineService:
    
#     def __init__(self, db: Session):
#         self.db = db
    
#     # ==================== CRUD Operations ====================
    
#     def get_wine_by_id(self, wine_id: int) -> Optional[Wine]:
#         """ID로 와인 조회 (모든 관계 데이터 포함)"""
#         return self.db.query(Wine).options(
#             joinedload(Wine.taste_profile),
#             joinedload(Wine.wine_notes),
#             joinedload(Wine.grape_varieties).joinedload(WineGrapeVariety.grape_variety),
#             joinedload(Wine.pairings).joinedload(Pairing.food)
#         ).filter(Wine.id == wine_id).first()
    
#     def get_wines(
#         self, 
#         skip: int = 0, 
#         limit: int = 100, 
#         search_params: Optional[WineSearchParams] = None,
#         sort_params: Optional[WineSortParams] = None
#     ) -> PaginatedWineResponse:
#         """와인 목록 조회 (검색, 정렬, 페이징 지원)"""
        
#         query = self.db.query(Wine)
        
#         # 검색 필터 적용
#         if search_params:
#             query = self._apply_search_filters(query, search_params)
        
#         # 총 개수 계산 (필터 적용 후)
#         total = query.count()
        
#         # 정렬 적용
#         if sort_params:
#             query = self._apply_sorting(query, sort_params)
        
#         # 페이징 적용
#         wines = query.offset(skip).limit(limit).all()
        
#         return PaginatedWineResponse(
#             items=wines,
#             total=total,
#             skip=skip,
#             limit=limit,
#             has_next=skip + limit < total,
#             has_prev=skip > 0
#         )
    
#     def create_wine(self, wine_data: WineCreate) -> Wine:
#         """새 와인 생성"""
#         try:
#             # 1. 메인 와인 생성
#             wine = Wine(
#                 **wine_data.dict(exclude={'taste_profile', 'wine_notes', 'grape_varieties', 'food_pairings'})
#             )
#             self.db.add(wine)
#             self.db.flush()  # ID 얻기 위해 flush
            
#             # 2. 맛 프로필 생성
#             taste_profile = TasteProfile(
#                 wine_id=wine.id,
#                 **wine_data.taste_profile.dict()
#             )
#             self.db.add(taste_profile)
            
#             # 3. 와인 노트 생성
#             for note_data in wine_data.wine_notes:
#                 wine_note = WineNote(
#                     wine_id=wine.id,
#                     **note_data.dict()
#                 )
#                 self.db.add(wine_note)
            
#             # 4. 포도 품종 처리
#             for grape_name in wine_data.grape_varieties:
#                 grape_variety = self.get_or_create_grape_variety(grape_name)
#                 wine_grape = WineGrapeVariety(
#                     wine_id=wine.id,
#                     grape_varieties_id=grape_variety.id,
#                     percent=100 // len(wine_data.grape_varieties)
#                 )
#                 self.db.add(wine_grape)
            
#             # 5. 음식 페어링 처리
#             for food_name in wine_data.food_pairings:
#                 food = self.get_or_create_food(food_name)
#                 pairing = Pairing(
#                     wine_id=wine.id,
#                     food_id=food.id
#                 )
#                 self.db.add(pairing)
            
#             self.db.commit()
#             self.db.refresh(wine)
#             return wine
            
#         except Exception as e:
#             self.db.rollback()
#             logger.error(f"와인 생성 실패: {e}")
#             raise e
    
#     def update_wine(self, wine_id: int, wine_update: WineUpdate) -> Optional[Wine]:
#         """와인 정보 업데이트"""
#         wine = self.get_wine_by_id(wine_id)
#         if not wine:
#             return None
        
#         try:
#             # 업데이트할 필드만 적용
#             update_data = wine_update.dict(exclude_unset=True)
#             for field, value in update_data.items():
#                 setattr(wine, field, value)
            
#             self.db.commit()
#             self.db.refresh(wine)
#             return wine
            
#         except Exception as e:
#             self.db.rollback()
#             logger.error(f"와인 업데이트 실패: {e}")
#             raise e
    
#     def delete_wine(self, wine_id: int) -> bool:
#         """와인 삭제"""
#         wine = self.get_wine_by_id(wine_id)
#         if not wine:
#             return False
        
#         try:
#             self.db.delete(wine)
#             self.db.commit()
#             return True
#         except Exception as e:
#             self.db.rollback()
#             logger.error(f"와인 삭제 실패: {e}")
#             raise e
    
#     # ==================== Search and Filter Methods ====================
    
#     def _apply_search_filters(self, query, search_params: WineSearchParams):
#         """검색 필터 적용"""
        
#         if search_params.q:
#             # 키워드 검색 (이름, 와이너리, 설명에서)
#             keyword = f"%{search_params.q}%"
#             query = query.filter(
#                 or_(
#                     Wine.name.ilike(keyword),
#                     Wine.winery.ilike(keyword),
#                     Wine.description.ilike(keyword)
#                 )
#             )
        
#         if search_params.country:
#             query = query.filter(Wine.country == search_params.country)
        
#         if search_params.region:
#             query = query.filter(Wine.region == search_params.region)
        
#         if search_params.winery:
#             query = query.filter(Wine.winery.ilike(f"%{search_params.winery}%"))
        
#         if search_params.wine_type:
#             query = query.filter(Wine.type == search_params.wine_type)
        
#         if search_params.min_price:
#             query = query.filter(Wine.price >= search_params.min_price)
        
#         if search_params.max_price:
#             query = query.filter(Wine.price <= search_params.max_price)
        
#         if search_params.min_rating:
#             query = query.filter(Wine.rating >= search_params.min_rating)
        
#         if search_params.vintage:
#             query = query.filter(Wine.vintage == search_params.vintage)
        
#         if search_params.grape_variety:
#             # 포도 품종으로 검색 (JOIN 필요)
#             query = query.join(WineGrapeVariety).join(GrapeVariety).filter(
#                 GrapeVariety.name.ilike(f"%{search_params.grape_variety}%")
#             )
        
#         if search_params.food_pairing:
#             # 음식 페어링으로 검색 (JOIN 필요)
#             query = query.join(Pairing).join(Food).filter(
#                 Food.name.ilike(f"%{search_params.food_pairing}%")
#             )
        
#         return query
    
#     def _apply_sorting(self, query, sort_params: WineSortParams):
#         """정렬 적용"""
#         sort_column = getattr(Wine, sort_params.sort_by, Wine.id)
        
#         if sort_params.order.lower() == "desc":
#             query = query.order_by(desc(sort_column))
#         else:
#             query = query.order_by(asc(sort_column))
        
#         return query
    
#     def get_similar_wines(self, wine_id: int, limit: int = 10) -> List[Wine]:
#         """비슷한 맛 프로필을 가진 와인 추천"""
#         target_wine = self.get_wine_by_id(wine_id)
#         if not target_wine or not target_wine.taste_profile:
#             return []
        
#         target_taste = target_wine.taste_profile
        
#         # 맛 프로필 유사도 기반 검색 (간단한 유클리드 거리 사용)
#         similar_wines = self.db.query(Wine).join(TasteProfile).filter(
#             and_(
#                 Wine.id != wine_id,
#                 Wine.type == target_wine.type  # 같은 타입의 와인만
#             )
#         ).all()
        
#         # 유사도 계산 및 정렬
#         def calculate_similarity(wine):
#             if not wine.taste_profile:
#                 return float('inf')
            
#             taste = wine.taste_profile
#             distance = (
#                 (target_taste.light_bold - taste.light_bold) ** 2 +
#                 (target_taste.dry_sweet - taste.dry_sweet) ** 2 +
#                 (target_taste.soft_acidic - taste.soft_acidic) ** 2 +
#                 (target_taste.smooth_tannic - taste.smooth_tannic) ** 2 +
#                 (target_taste.gentle_fizzy - taste.gentle_fizzy) ** 2
#             ) ** 0.5
#             return distance
        
#         similar_wines.sort(key=calculate_similarity)
#         return similar_wines[:limit]
    
#     # ==================== Helper Methods ====================
    
#     def get_or_create_food(self, food_name: str) -> Food:
#         """음식이 없으면 생성하고, 음식 객체 반환"""
#         food = self.db.query(Food).filter(Food.name == food_name).first()
#         if not food:
#             food = Food(name=food_name)
#             self.db.add(food)
#             self.db.flush()
#         return food
    
#     def get_or_create_grape_variety(self, grape_name: str) -> GrapeVariety:
#         """포도 품종이 없으면 생성하고, 포도 품종 객체 반환"""
#         grape = self.db.query(GrapeVariety).filter(GrapeVariety.name == grape_name).first()
#         if not grape:
#             grape = GrapeVariety(name=grape_name)
#             self.db.add(grape)
#             self.db.flush()
#         return grape
    
#     # ==================== Statistics Methods ====================
    
#     def get_wine_stats(self) -> WineStats:
#         """전체 와인 통계"""
#         total_wines = self.db.query(Wine).count()
#         total_wineries = self.db.query(Wine.winery).distinct().count()
#         total_countries = self.db.query(Wine.country).distinct().count()
#         total_regions = self.db.query(Wine.region).distinct().count()
        
#         # 평균 가격 및 평점
#         avg_stats = self.db.query(
#             func.avg(Wine.price).label('avg_price'),
#             func.avg(Wine.rating).label('avg_rating'),
#             func.min(Wine.price).label('min_price'),
#             func.max(Wine.price).label('max_price')
#         ).first()
        
#         # 타입별 통계
#         type_stats = self.db.query(
#             Wine.type,
#             func.count(Wine.id).label('count'),
#             func.avg(Wine.price).label('avg_price'),
#             func.avg(Wine.rating).label('avg_rating'),
#             func.min(Wine.price).label('min_price'),
#             func.max(Wine.price).label('max_price')
#         ).group_by(Wine.type).all()
        
#         # 국가별 상위 10개 통계
#         country_stats = self.db.query(
#             Wine.country,
#             func.count(Wine.id).label('count'),
#             func.avg(Wine.price).label('avg_price'),
#             func.avg(Wine.rating).label('avg_rating')
#         ).group_by(Wine.country).order_by(func.count(Wine.id).desc()).limit(10).all()
        
#         return WineStats(
#             total_wines=total_wines,
#             total_wineries=total_wineries,
#             total_countries=total_countries,
#             total_regions=total_regions,
#             avg_price=float(avg_stats.avg_price or 0),
#             avg_rating=float(avg_stats.avg_rating or 0),
#             price_range={
#                 "min": float(avg_stats.min_price or 0),
#                 "max": float(avg_stats.max_price or 0)
#             },
#             rating_distribution={},  # 추후 구현
#             by_type=[
#                 {
#                     "type": stat.type,
#                     "count": stat.count,
#                     "avg_price": float(stat.avg_price),
#                     "avg_rating": float(stat.avg_rating),
#                     "min_price": float(stat.min_price),
#                     "max_price": float(stat.max_price)
#                 }
#                 for stat in type_stats
#             ],
#             by_country=[
#                 {
#                     "country": stat.country,
#                     "count": stat.count,
#                     "avg_price": float(stat.avg_price),
#                     "avg_rating": float(stat.avg_rating)
#                 }
#                 for stat in country_stats
#             ]
#         )
