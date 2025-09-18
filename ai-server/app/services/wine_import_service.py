
import pandas as pd
import re
import html
import ast
from typing import List, Dict, Tuple
import logging
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.wine import Wine, TasteProfile, GrapeVariety, WineGrapeVariety, Food, Pairing, WineNote, Note
from app.schemas.wine import WineImportStats, WineImportResult

logger = logging.getLogger(__name__)

"""
Wine Import Service - CSV 데이터 가져오기 전용 서비스
"""

class WineImportService:
    
    def __init__(self, db: Session):
        self.db = db
    
    def clean_text(self, text: str) -> str:
        """텍스트 정리 (HTML 엔티티 디코딩, 특수문자 처리)"""
        if pd.isna(text) or text == '':
            return ''
        
        # HTML 엔티티 디코딩 (&#39; -> ')
        text = html.unescape(str(text))
        
        # 기타 정리
        text = text.strip()
        
        return text

    def parse_taste_data(self, taste_data_str: str) -> Dict[str, int]:
        """_taste_data 컬럼의 딕셔너리 문자열을 파싱"""
        try:
            if pd.isna(taste_data_str) or taste_data_str == '':
                return {'light_bold': 50, 'dry_sweet': 50, 'soft_acidic': 50, 'smooth_tannic': 50, 'gentle_fizzy': 5}
            
            # 문자열을 딕셔너리로 변환
            taste_dict = ast.literal_eval(taste_data_str)
            
            # row_index 제거하고 taste 값들만 반환
            return {
                'light_bold': taste_dict.get('light_bold', 50),
                'dry_sweet': taste_dict.get('dry_sweet', 50), 
                'soft_acidic': taste_dict.get('soft_acidic', 50),
                'smooth_tannic': taste_dict.get('smooth_tannic', 50),
                'gentle_fizzy': taste_dict.get('gentle_fizzy', 5)
            }
        except Exception as e:
            logger.warning(f"taste_data 파싱 실패: {taste_data_str} - {e}")
            return {'light_bold': 50, 'dry_sweet': 50, 'soft_acidic': 50, 'smooth_tannic': 50, 'gentle_fizzy': 5}

    def parse_smell_string(self, smell_str: str) -> List[Tuple[str, int]]:
        """smell 문자열 파싱 (예: 'oaky(10652); earthy(5037)')"""
        if pd.isna(smell_str) or smell_str == '':
            return []
        
        smells = []
        # 정규표현식으로 태그(점수) 패턴 찾기
        pattern = r'([^;(]+)\((\d+)\)'
        matches = re.findall(pattern, smell_str)
        
        for tag, score in matches:
            cleaned_tag = self.clean_text(tag.strip().lower())
            if cleaned_tag:
                smells.append((cleaned_tag, int(score)))
        
        return smells

    def parse_pairing_string(self, pairing_str: str) -> List[str]:
        """pairing 문자열 파싱 (예: 'Beef; Lamb; Veal; Poultry')"""
        if pd.isna(pairing_str) or pairing_str == '':
            return []
        
        pairings = [self.clean_text(p.strip()) for p in pairing_str.split(';')]
        return [p for p in pairings if p]  # 빈 문자열 제거

    def parse_grapes_string(self, grapes_str: str) -> List[str]:
        """포도 품종 문자열 파싱"""
        if pd.isna(grapes_str) or grapes_str == '':
            return []
        
        # 쉼표나 다른 구분자로 분리
        grape_list = re.split(r'[,;]', str(grapes_str))
        cleaned_grapes = []
        
        for grape in grape_list:
            # 퍼센테이지 제거 (예: "100% Sauvignon Blanc" -> "Sauvignon Blanc")
            cleaned_grape = re.sub(r'\d+%\s*', '', grape.strip())
            cleaned_grape = self.clean_text(cleaned_grape)
            if cleaned_grape:
                cleaned_grapes.append(cleaned_grape)
        
        return cleaned_grapes

    def get_or_create_food(self, food_name: str) -> Food:
        """음식이 없으면 생성하고, 음식 객체 반환"""
        food = self.db.query(Food).filter(Food.name == food_name).first()
        if not food:
            food = Food(name=food_name)
            self.db.add(food)
            self.db.flush()
        return food

    def get_or_create_grape_variety(self, grape_name: str) -> GrapeVariety:
        """포도 품종이 없으면 생성하고, 포도 품종 객체 반환"""
        grape = self.db.query(GrapeVariety).filter(GrapeVariety.name == grape_name).first()
        if not grape:
            grape = GrapeVariety(name=grape_name)
            self.db.add(grape)
            self.db.flush()
        return grape

    def import_wine_data(self, df: pd.DataFrame) -> WineImportResult:
        """와인 데이터를 SQLAlchemy로 가져오기"""
        
        try:
            total_rows = len(df)
            imported_count = 0
            error_count = 0
            
            logger.info(f"총 {total_rows}개 와인 데이터 가져오기 시작")
            
            for idx, row in df.iterrows():
                try:
                    # 1. 텍스트 데이터 정리
                    name = self.clean_text(row['name'])
                    winery = self.clean_text(row['winery'])
                    description = self.clean_text(row['description'])
                    country = self.clean_text(row['country'])
                    region = self.clean_text(row['region'])
                    
                    # 2. 메인 와인 객체 생성
                    wine = Wine(
                        name=name,
                        vintage=int(row['vintage']) if pd.notna(row['vintage']) else None,
                        country=country,
                        region=region,
                        winery=winery,
                        price=float(row['price']) if pd.notna(row['price']) else 0,
                        img_url=row['img_url'] if row['img_url'] != '' else None,
                        rating=None,  # user_rating은 현재 사용 안 함
                        expert_rating=float(row['rating']) if pd.notna(row['rating']) else None,
                        expert_rating_count=int(row['rating_count']) if pd.notna(row['rating_count']) else 0,
                        type=self.clean_text(row['type']),
                        description=description,
                        abv=float(row['abv']) if pd.notna(row['abv']) else 13.0,
                    )
                    
                    self.db.add(wine)
                    self.db.flush()  # wine.id를 얻기 위해 flush
                    
                    # 3. taste_profiles 생성
                    taste_data = self.parse_taste_data(row.get('_taste_data', ''))
                    taste_profile = TasteProfile(
                        wine_id=wine.id,
                        bold=taste_data['light_bold'],
                        tannic=taste_data['smooth_tannic'],
                        sweet=taste_data['dry_sweet'],
                        acidic=taste_data['soft_acidic'],
                        fizzy=taste_data['gentle_fizzy']
                    )
                    self.db.add(taste_profile)
                    
                    # 4. grape_varieties 처리
                    grapes = self.parse_grapes_string(row.get('grapes', ''))
                    for grape_name in grapes:
                        if grape_name:
                            grape_variety = self.get_or_create_grape_variety(grape_name)
                            
                            # 와인-포도 관계 생성
                            percent = 100 // len(grapes) if len(grapes) > 0 else 100
                            wine_grape = WineGrapeVariety(
                                wine_id=wine.id,
                                grape_varieties_id=grape_variety.id,
                                percent=percent
                            )
                            self.db.add(wine_grape)
                    
                    # 5. foods 및 pairing 처리
                    pairings = self.parse_pairing_string(row.get('pairing', ''))
                    for food_name in pairings:
                        food = self.get_or_create_food(food_name)
                        
                        # 와인-음식 페어링 생성
                        pairing = Pairing(
                            wine_id=wine.id,
                            food_id=food.id
                        )
                        self.db.add(pairing)
                    
                    # 6. wine_notes 처리 (smell 데이터)
                    smells = self.parse_smell_string(row.get('smell', ''))
                    for smell_tag, intensity in smells:
                        # Note 마스터 테이블에서 해당 향 찾기 또는 생성
                        note_obj = self.db.query(Note).filter(Note.aroma == smell_tag).first()
                        if not note_obj:
                            note_obj = Note(aroma=smell_tag)
                            self.db.add(note_obj)
                            self.db.flush()

                        wine_note = WineNote(
                            wine_id=wine.id,
                            note_id=note_obj.id,
                            mention_cnt=intensity
                        )
                        self.db.add(wine_note)
                    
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
            self.db.commit()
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
        """가져오기 결과 통계"""
        stats = {}
        
        # 기본 통계
        stats['wines'] = self.db.query(Wine).count()
        stats['taste_profiles'] = self.db.query(TasteProfile).count()
        stats['grape_varieties'] = self.db.query(GrapeVariety).count()
        stats['foods'] = self.db.query(Food).count()
        stats['wine_notes'] = self.db.query(WineNote).count()
        stats['pairings'] = self.db.query(Pairing).count()
        
        # 와인 타입별 통계
        type_stats = self.db.query(
            Wine.type,
            func.count(Wine.id).label('count'),
            func.avg(Wine.price).label('avg_price'),
            func.avg(Wine.expert_rating).label('avg_rating')  # expert_rating의 평균을 계산
        ).group_by(Wine.type).order_by(func.count(Wine.id).desc()).all()
        
        stats['by_type'] = [
            {
                'type': stat.type,
                'count': stat.count,
                'avg_price': float(stat.avg_price) if stat.avg_price is not None else 0.0,
                'avg_rating': float(stat.avg_rating) if stat.avg_rating is not None else 0.0
            }
            for stat in type_stats
        ]
        
        return WineImportStats(**stats)