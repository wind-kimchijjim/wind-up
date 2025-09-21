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
        self.csv_path = "app/wines.csv"
        self.price_scaler = MinMaxScaler()
        
        # 정규화 파라미터
        self.abv_min = 0.5
        self.abv_max = 22.0
        self.rating_min = 2.7
        self.rating_max = 4.9
        
    def load_wine_data(self):
        """전처리된 CSV 파일에서 와인 데이터 로드 및 KNN 모델 구성"""
        try:
            # 단순 CSV 로드 (전처리된 데이터)
            df = pd.read_csv(self.csv_path, encoding='utf-8')
            print(f"CSV 파일 로드 완료: {len(df)}개 와인 데이터")
            
            # 데이터 처리
            self.wine_data = []
            feature_vectors_list = []
            
            for idx, row in df.iterrows():
                # 맛 특성 데이터 (새로운 컬럼 구조)
                taste_data = {
                    'bold': row['bold'],
                    'sweet': row['sweet'],
                    'acidic': row['acidic'],
                    'tannic': row['tannic'],
                    'fizzy': row['fizzy']
                }
                
                # 14차원 벡터 생성
                feature_vector = self._create_feature_vector_simple(row, taste_data)
                
                wine_info = {
                    'id': row['id'],
                    'name': row['name'],
                    'type': row['type'],
                    'vintage': row.get('vintage', ''),
                    'country': row['country'],
                    'region': row['region'],
                    'winery': row['winery'],
                    'price': row['price'],
                    'rating': row['expert_rating'],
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
            
            print(f"데이터 처리 완료: {len(self.wine_data)}개 와인")
            
            # 특성 벡터를 numpy 배열로 변환
            self.feature_vectors = np.array(feature_vectors_list)
            
            # 가격 정규화를 위한 scaler 학습
            prices = [wine['price'] for wine in self.wine_data]
            price_logs = np.log1p(prices).reshape(-1, 1)
            self.price_scaler.fit(price_logs)
            
            # 모든 벡터 재생성 (가격 정규화 적용)
            self._update_feature_vectors()
            
            # KNN 모델 학습
            n_neighbors = min(20, len(self.wine_data))
            self.knn_model = NearestNeighbors(n_neighbors=n_neighbors, metric='euclidean')
            self.knn_model.fit(self.feature_vectors)
            
            print(f"✅ KNN 모델 학습 완료: {len(self.wine_data)}개 와인, {self.feature_vectors.shape[1]}차원")
            
        except Exception as e:
            logging.error(f"와인 데이터 로드 실패: {e}")
            raise
    
    def _create_feature_vector_simple(self, row: pd.Series, taste_data: Dict) -> np.ndarray:
        """전처리된 데이터를 14차원 벡터로 변환 (간소화 버전)"""
        
        # 1. Type 원-핫 인코딩 (6차원)
        type_mapping = {
            'Dessert': 0, 'Fortified': 1, 'Red': 2,
            'Rosé': 3, 'Sparkling': 4, 'White': 5
        }
        type_vector = [0] * 6
        wine_type = row['type']
        if wine_type in type_mapping:
            type_vector[type_mapping[wine_type]] = 1
        else:
            type_vector[5] = 1  # 기본값 White
        
        # 2. 가격 (임시 - 나중에 업데이트)
        price_normalized = 0.5
        
        # 3. ABV 정규화
        abv = row['abv']
        abv_normalized = (abv - self.abv_min) / (self.abv_max - self.abv_min)
        abv_normalized = max(0, min(1, abv_normalized))
        
        # 4. Rating 정규화
        rating = row['rating']
        rating_normalized = (rating - self.rating_min) / (self.rating_max - self.rating_min)
        rating_normalized = max(0, min(1, rating_normalized))
        
        # 5. 맛 특성 정규화 (5차원)
        taste_features = [
            taste_data['bold'] / 100.0,
            taste_data['sweet'] / 100.0,
            taste_data['acidic'] / 100.0,
            taste_data['tannic'] / 100.0,
            taste_data['fizzy'] / 100.0
        ]
        
        # 14차원 벡터 구성
        vector = np.array(type_vector + [price_normalized, abv_normalized, rating_normalized] + taste_features)
        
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
                
                try:
                    vintage = int(wine['vintage'])
                except (ValueError, TypeError):
                    vintage = None
                
                recommendations.append({
                    'rank': i + 1,
                    'wine_id': wine['id'],
                    'name': wine['name'],
                    'type': wine['type'],
                    'vintage': vintage,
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
        
        # 1. Type 원-핫 인코딩 (6차원) - _create_feature_vector_simple과 동일한 로직
        type_mapping = {
            'Dessert': 0, 'Fortified': 1, 'Red': 2,
            'Rosé': 3, 'Sparkling': 4, 'White': 5
        }
        type_vector = [0] * 6
        # LLM이 생성하는 타입('Red wine')과 데이터 타입('Red') 간의 매핑 추가
        llm_to_data_type_map = {
            'Dessert wine': 'Dessert', 'Fortified Wine': 'Fortified', 'Red wine': 'Red',
            'Rosé wine': 'Rosé', 'Sparkling wine': 'Sparkling', 'White wine': 'White'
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

        # 3. ABV 정규화
        abv = preferences.get('abv', 13.0)
        abv_normalized = (abv - self.abv_min) / (self.abv_max - self.abv_min)
        abv_normalized = max(0, min(1, abv_normalized))

        # 4. Rating 정규화
        rating = preferences.get('rating', 4.1)
        rating_normalized = (rating - self.rating_min) / (self.rating_max - self.rating_min)
        rating_normalized = max(0, min(1, rating_normalized))

        # 5. 맛 특성 정규화 (5차원)
        taste_features = [
            preferences.get('bold', 50) / 100.0,
            preferences.get('sweet', 50) / 100.0,
            preferences.get('acidic', 50) / 100.0,
            preferences.get('tannic', 50) / 100.0,
            preferences.get('fizzy', 5) / 100.0
        ]

        # 14차원 벡터 구성
        vector = np.array(type_vector + [price_normalized, abv_normalized, rating_normalized] + taste_features)
        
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