import pandas as pd
import numpy as np
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import MinMaxScaler
import ast
import os
import re
from typing import Dict, List, Optional
import logging

class WineKnnService:
    def __init__(self):
        self.wine_data = []
        self.feature_vectors = None
        self.knn_model = None
        self.csv_path = "app/processed_wine_data.csv"
        self.price_scaler = MinMaxScaler()
        
        # 정규화 파라미터
        self.abv_min = 0.5
        self.abv_max = 22.0
        self.rating_min = 2.7
        self.rating_max = 4.9
        
    def load_wine_data(self):
        """CSV 파일에서 와인 데이터 로드 및 KNN 모델 구성"""
        try:
            # 인코딩 시도 순서 (특수문자 처리 가능한 순서)
            encodings = ['utf-8-sig', 'utf-8', 'cp1252', 'iso-8859-1', 'latin1']
            df = None
            used_encoding = None
            
            for encoding in encodings:
                try:
                    df = pd.read_csv(self.csv_path, encoding=encoding)
                    used_encoding = encoding
                    print(f"CSV 파일 로드 완료 (인코딩: {encoding}): {len(df)}개 와인 데이터")
                    break
                except (UnicodeDecodeError, UnicodeError):
                    continue
                except Exception as e:
                    print(f"인코딩 {encoding} 시도 중 오류: {e}")
                    continue
            
            if df is None:
                # 마지막 수단: 에러 문자 무시하고 읽기
                try:
                    df = pd.read_csv(self.csv_path, encoding='utf-8', errors='ignore')
                    print("UTF-8 에러 무시 모드로 CSV 로드 성공")
                except Exception as e:
                    raise ValueError(f"모든 인코딩 시도 실패: {e}")
            
            # 데이터 정제 (특수문자 문제 해결)
            if 'type' in df.columns:
                # Rosé를 Rose로 변환하여 매핑 문제 해결
                df['type'] = df['type'].str.replace('Rosé', 'Rose', regex=False)
                df['type'] = df['type'].str.replace('é', 'e', regex=False)
            
            # 데이터 전처리 및 벡터 생성
            self.wine_data = []
            feature_vectors_list = []
            
            print(f"처리 시작: 총 {len(df)}개 행")
            
            for idx, row in df.iterrows():
                try:
                    # 디버깅용 출력 (처음 5개와 문제가 생긴 행들)
                    if idx < 5 or idx % 5000 == 0:
                        print(f"행 {idx} 처리 중: type={row.get('type')}, abv={row.get('abv')}, rating={row.get('rating')}")
                    
                    # 맛 특성 파싱
                    taste_data = self._parse_taste_data(row['_taste_data'])
                    if taste_data is None:
                        if idx < 10:  # 처음 몇 개만 로그
                            print(f"행 {idx}: 맛 데이터 파싱 실패")
                        continue
                    
                    # 14차원 벡터 생성
                    feature_vector = self._create_feature_vector(row, taste_data)
                    
                    wine_info = {
                        'id': idx,
                        'name': row['name'],
                        'type': row['type'],
                        'vintage': row.get('vintage', ''),
                        'country': row['country'],
                        'region': row['region'],
                        'winery': row['winery'],
                        'price': row['price'],
                        'rating': row['rating'],
                        'abv': row['abv'],
                        'description': row['description'],
                        'img_url': row['img_url'],
                        'grapes': row.get('grapes', ''),
                        'pairing': row.get('pairing', ''),
                        'feature_vector': feature_vector,
                        **taste_data
                    }
                    
                    self.wine_data.append(wine_info)
                    feature_vectors_list.append(feature_vector)
                    
                except Exception as e:
                    if idx < 20 or idx % 1000 == 0:  # 너무 많은 로그 방지
                        print(f"행 {idx} 처리 실패: {e}")
                    continue
            
            print(f"처리 완료: {len(self.wine_data)}개 와인 데이터 생성")
            
            if not feature_vectors_list:
                raise ValueError("처리된 와인 데이터가 없습니다.")
            
            # 특성 벡터를 numpy 배열로 변환
            self.feature_vectors = np.array(feature_vectors_list)
            
            # NaN 값 검사 및 처리
            final_nan_mask = np.isnan(self.feature_vectors)
            if np.any(final_nan_mask):
                total_nan_count = np.sum(final_nan_mask)
                nan_rows = np.sum(np.any(final_nan_mask, axis=1))
                print(f"⚠️ 최종 벡터에 NaN 발견: 총 {total_nan_count}개 (영향받는 행: {nan_rows}개)")
                
                # NaN이 있는 컬럼별 개수 확인
                nan_per_column = np.sum(final_nan_mask, axis=0)
                feature_names = ['dessert', 'fortified', 'red', 'rose', 'sparkling', 'white', 
                                'price', 'abv', 'rating', 'light_bold', 'dry_sweet', 
                                'soft_acidic', 'smooth_tannic', 'gentle_fizzy']
                
                for i, (name, count) in enumerate(zip(feature_names, nan_per_column)):
                    if count > 0:
                        print(f"  - {name}: {count}개 NaN")
                
                # NaN이 있는 행 제거
                valid_mask = ~np.any(final_nan_mask, axis=1)
                self.feature_vectors = self.feature_vectors[valid_mask]
                self.wine_data = [wine for i, wine in enumerate(self.wine_data) if valid_mask[i]]
                
                print(f"NaN 제거 완료: {len(self.wine_data)}개 와인 데이터 유지")
            else:
                print("✅ 최종 벡터에 NaN 없음")
            
            # 무한대 값 검사
            inf_mask = ~np.isfinite(self.feature_vectors)
            if np.any(inf_mask):
                print(f"⚠️ 무한대 값 발견, 클리핑 처리")
                self.feature_vectors = np.clip(self.feature_vectors, -1000, 1000)
            
            # 가격 정규화를 위한 scaler 학습
            prices = [wine['price'] for wine in self.wine_data]
            price_logs = np.log1p(prices).reshape(-1, 1)
            self.price_scaler.fit(price_logs)
            
            # 모든 벡터 재생성 (가격 정규화 적용)
            self._update_feature_vectors()
            
            # 최종 NaN 검사
            if np.any(np.isnan(self.feature_vectors)):
                print("⚠️ 최종 벡터에 NaN이 있어서 제거합니다")
                valid_mask = ~np.any(np.isnan(self.feature_vectors), axis=1)
                self.feature_vectors = self.feature_vectors[valid_mask]
                self.wine_data = [wine for i, wine in enumerate(self.wine_data) if valid_mask[i]]
                print(f"최종 데이터: {len(self.wine_data)}개 와인")
            
            # KNN 모델 학습
            n_neighbors = min(20, len(self.wine_data))
            self.knn_model = NearestNeighbors(n_neighbors=n_neighbors, metric='euclidean')
            self.knn_model.fit(self.feature_vectors)
            
            print(f"✅ KNN 모델 학습 완료: {len(self.wine_data)}개 와인, {self.feature_vectors.shape[1]}차원")
            
        except Exception as e:
            logging.error(f"와인 데이터 로드 실패: {e}")
            raise
    
    def _parse_taste_data(self, taste_str: str) -> Optional[Dict]:
        """_taste_data 컬럼의 JSON 문자열 파싱 - 개선된 버전"""
        if pd.isna(taste_str) or not taste_str.strip():
            return None
        
        try:
            # 기본 파싱 시도
            taste_dict = ast.literal_eval(taste_str)
            return taste_dict
        except (ValueError, SyntaxError) as e:
            # 파싱 실패 시 정규식으로 추출 시도
            try:
                patterns = {
                    'light_bold': r"'light_bold':\s*(\d+)",
                    'dry_sweet': r"'dry_sweet':\s*(\d+)",
                    'soft_acidic': r"'soft_acidic':\s*(\d+)",
                    'smooth_tannic': r"'smooth_tannic':\s*(\d+)",
                    'gentle_fizzy': r"'gentle_fizzy':\s*(\d+)"
                }
                
                result = {}
                for key, pattern in patterns.items():
                    match = re.search(pattern, taste_str)
                    if match:
                        result[key] = int(match.group(1))
                    else:
                        result[key] = 50 if key != 'gentle_fizzy' else 5  # 기본값
                
                if result:
                    return result
            except:
                pass
                
            # 완전 실패 시 기본값 반환
            return {
                'light_bold': 50, 'dry_sweet': 50, 'soft_acidic': 50,
                'smooth_tannic': 50, 'gentle_fizzy': 5
            }
    
    def _create_feature_vector(self, row: pd.Series, taste_data: Dict) -> np.ndarray:
        """와인 데이터를 14차원 벡터로 변환 (초기 버전 - 가격 정규화 전)"""
        
        # 1. Type 원-핫 인코딩 (6차원)
        type_mapping = {
            'Dessert': 0, 'Fortified': 1, 'Red': 2,
            'Rose': 3, 'Sparkling': 4, 'White': 5
        }
        type_vector = [0] * 6
        wine_type = str(row['type']).strip()
        if wine_type in type_mapping:
            type_vector[type_mapping[wine_type]] = 1
        else:
            # 기본값으로 White 설정
            type_vector[5] = 1
        
        # 2. 가격 (임시 - 나중에 업데이트)
        price_normalized = 0.5  # 임시값
        
        # 3. ABV 정규화 (안전한 변환)
        try:
            abv = pd.to_numeric(row['abv'], errors='coerce')
            if pd.isna(abv):
                abv = 13.0  # 기본값
        except:
            abv = 13.0
        
        abv_normalized = (abv - self.abv_min) / (self.abv_max - self.abv_min)
        abv_normalized = max(0, min(1, abv_normalized))
        
        # 4. Rating 정규화 (안전한 변환)
        try:
            rating = pd.to_numeric(row['rating'], errors='coerce')
            if pd.isna(rating):
                rating = 4.1  # 기본값
        except:
            rating = 4.1
        
        rating_normalized = (rating - self.rating_min) / (self.rating_max - self.rating_min)
        rating_normalized = max(0, min(1, rating_normalized))
        
        # 5. 맛 특성 정규화 (5차원) - 안전한 변환
        taste_features = []
        taste_keys = ['light_bold', 'dry_sweet', 'soft_acidic', 'smooth_tannic', 'gentle_fizzy']
        default_values = [50, 50, 50, 50, 5]
        
        for key, default in zip(taste_keys, default_values):
            try:
                value = taste_data.get(key, default)
                value = pd.to_numeric(value, errors='coerce')
                if pd.isna(value):
                    value = default
                taste_features.append(value / 100.0)
            except:
                taste_features.append(default / 100.0)
        
        # 14차원 벡터 구성
        vector = np.array(type_vector + [price_normalized, abv_normalized, rating_normalized] + taste_features)
        
        # NaN 검사 및 처리
        if np.any(np.isnan(vector)):
            print(f"⚠️ NaN 벡터 생성됨, 기본값으로 대체")
            vector = np.nan_to_num(vector, nan=0.5)
        
        return vector
    
    def _update_feature_vectors(self):
        """가격 정규화 적용 후 모든 특성 벡터 업데이트"""
        updated_vectors = []
        
        for wine in self.wine_data:
            # 가격 정규화
            try:
                price_log = np.log1p(wine['price'])
                price_normalized = self.price_scaler.transform([[price_log]])[0][0]
            except:
                price_normalized = 0.5  # 기본값
            
            # 기존 벡터에서 가격 부분만 업데이트
            feature_vector = wine['feature_vector'].copy()
            feature_vector[6] = price_normalized  # 가격은 7번째 요소 (인덱스 6)
            
            wine['feature_vector'] = feature_vector
            updated_vectors.append(feature_vector)
        
        self.feature_vectors = np.array(updated_vectors)
    
    def recommend_wines(self, preferences: Dict, k: int = 5) -> List[Dict]:
        """사용자 선호도 기반 와인 추천"""
        if self.knn_model is None:
            self.load_wine_data()
        
        try:
            # 사용자 벡터 생성
            user_vector = self._create_user_vector(preferences)
            
            # KNN 추천
            distances, indices = self.knn_model.kneighbors(user_vector.reshape(1, -1), n_neighbors=min(k, len(self.wine_data)))
            
            # 결과 정리
            recommendations = []
            for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
                wine = self.wine_data[idx]
                similarity_score = 1 / (1 + distance)
                
                recommendations.append({
                    'rank': i + 1,
                    'wine_id': wine['id'],
                    'name': wine['name'],
                    'type': wine['type'],
                    'vintage': wine['vintage'],
                    'country': wine['country'],
                    'region': wine['region'],
                    'winery': wine['winery'],
                    'price': wine['price'],
                    'rating': wine['rating'],
                    'abv': wine['abv'],
                    'description': wine['description'][:200] + '...' if len(str(wine['description'])) > 200 else str(wine['description']),
                    'img_url': wine['img_url'],
                    'grapes': wine['grapes'],
                    'similarity_score': round(similarity_score, 3),
                    'distance': round(distance, 3)
                })
            
            return recommendations
            
        except Exception as e:
            logging.error(f"와인 추천 실패: {e}")
            return []
    
    def _create_user_vector(self, preferences: Dict) -> np.ndarray:
        """사용자 선호도를 14차원 벡터로 변환 (데이터 생성 로직과 통일)"""
        
        # 1. Type 원-핫 인코딩 (6차원) - _create_feature_vector와 동일한 로직
        type_mapping = {
            'Dessert': 0, 'Fortified': 1, 'Red': 2,
            'Rose': 3, 'Sparkling': 4, 'White': 5
        }
        type_vector = [0] * 6
        # LLM이 생성하는 타입('Red wine')과 데이터 타입('Red') 간의 매핑 추가
        llm_to_data_type_map = {
            'Dessert wine': 'Dessert', 'Fortified Wine': 'Fortified', 'Red wine': 'Red',
            'Rosé wine': 'Rose', 'Sparkling wine': 'Sparkling', 'White wine': 'White'
        }

        wine_type_from_pref = preferences.get('type', 'White')
        # LLM 타입을 데이터 타입으로 변환
        final_wine_type = llm_to_data_type_map.get(wine_type_from_pref, wine_type_from_pref)

        if final_wine_type in type_mapping:
            type_vector[type_mapping[final_wine_type]] = 1
        else:
            type_vector[type_mapping['White']] = 1 # 기본값

        # 2. 가격 정규화
        try:
            price = pd.to_numeric(preferences.get('price', 15000), errors='coerce')
            if pd.isna(price):
                price = 15000
            price_log = np.log1p(price)
            price_normalized = self.price_scaler.transform([[price_log]])[0][0]
        except:
            price_normalized = 0.5

        # 3. ABV 정규화 (안전한 변환 추가)
        try:
            abv = pd.to_numeric(preferences.get('abv', 13.0), errors='coerce')
            if pd.isna(abv):
                abv = 13.0
        except:
            abv = 13.0
        abv_normalized = (abv - self.abv_min) / (self.abv_max - self.abv_min)
        abv_normalized = max(0, min(1, abv_normalized))

        # 4. Rating 정규화 (안전한 변환 추가)
        try:
            rating = pd.to_numeric(preferences.get('rating', 4.1), errors='coerce')
            if pd.isna(rating):
                rating = 4.1
        except:
            rating = 4.1
        rating_normalized = (rating - self.rating_min) / (self.rating_max - self.rating_min)
        rating_normalized = max(0, min(1, rating_normalized))

        # 5. 맛 특성 정규화 (5차원)
        taste_features = [
            preferences.get('light_bold', 50) / 100.0,
            preferences.get('dry_sweet', 50) / 100.0,
            preferences.get('soft_acidic', 50) / 100.0,
            preferences.get('smooth_tannic', 50) / 100.0,
            preferences.get('gentle_fizzy', 5) / 100.0
        ]

        # 14차원 벡터 구성
        vector = np.array(type_vector + [price_normalized, abv_normalized, rating_normalized] + taste_features)
        
        # 안전성 검사
        if np.any(np.isnan(vector)):
            vector = np.nan_to_num(vector, nan=0.5)
        
        return vector
    
    def get_wine_stats(self) -> Dict:
        """와인 데이터 통계 정보"""
        if not self.wine_data:
            return {}
        
        try:
            prices = [wine['price'] for wine in self.wine_data]
            ratings = [wine['rating'] for wine in self.wine_data]
            abvs = [wine['abv'] for wine in self.wine_data]
            
            return {
                'total_wines': len(self.wine_data),
                'price_range': {'min': min(prices), 'max': max(prices)},
                'rating_range': {'min': min(ratings), 'max': max(ratings)},
                'abv_range': {'min': min(abvs), 'max': max(abvs)},
                'wine_types': list(set([wine['type'] for wine in self.wine_data]))
            }
        except Exception as e:
            return {'error': str(e), 'total_wines': len(self.wine_data)}

    def is_model_ready(self) -> bool:
        """모델이 준비되었는지 확인"""
        return self.knn_model is not None and self.feature_vectors is not None

    def initialize_model(self) -> Dict:
        """모델 초기화"""
        try:
            self.load_wine_data()
            return {"status": "success", "message": "모델이 성공적으로 초기화되었습니다."}
        except Exception as e:
            logging.error(f"모델 초기화 실패: {e}")
            return {"status": "error", "message": str(e)}