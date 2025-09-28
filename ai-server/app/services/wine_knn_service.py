from sklearn.metrics.pairwise import euclidean_distances
from sklearn.preprocessing import MinMaxScaler
from sklearn.neighbors import NearestNeighbors
import pandas as pd
import numpy as np
import logging
from typing import Dict, List

class WineKnnService:
    def __init__(self):
        self.wine_data = []
        self.feature_vectors = None
        self.knn_model = None
        self.csv_path = "app/wines.csv"
        self.price_scaler = MinMaxScaler()
        self.id_to_idx_map = {}
        
        # 정규화 파라미터
        self.abv_min = 0.5
        self.abv_max = 22.0
        self.rating_min = 2.7
        self.rating_max = 4.9
        
    def load_wine_data(self):
        """전처리된 CSV 파일에서 와인 데이터 로드 및 KNN 모델 구성"""
        try:
            df = pd.read_csv(self.csv_path, encoding='utf-8')
            print(f"CSV 파일 로드 완료: {len(df)}개 와인 데이터")
            
            self.wine_data = []
            feature_vectors_list = []
            
            for idx, row in df.iterrows():
                taste_data = {
                    'bold': row['bold'], 'sweet': row['sweet'], 'acidic': row['acidic'],
                    'tannic': row['tannic'], 'fizzy': row['fizzy']
                }
                feature_vector = self._create_feature_vector_simple(row, taste_data)
                
                wine_info = {
                    'id': row['id'], 'name': row['name'], 'type': row['type'],
                    'vintage': row.get('vintage', ''), 'country': row['country'],
                    'region': row['region'], 'winery': row['winery'], 'price': row['price'],
                    'rating': row['expert_rating'], 'abv': row['abv'], 'description': row['description'],
                    'img_url': row['img_url'], 'grapes': row.get('grapes', ''),
                    'pairing': row.get('pairing', ''), 'feature_vector': feature_vector,
                    **taste_data
                }
                self.wine_data.append(wine_info)
                feature_vectors_list.append(feature_vector)
            
            print(f"데이터 처리 완료: {len(self.wine_data)}개 와인")
            
            self.feature_vectors = np.array(feature_vectors_list)
            prices = [wine['price'] for wine in self.wine_data]
            price_logs = np.log1p(prices).reshape(-1, 1)
            self.price_scaler.fit(price_logs)
            self._update_feature_vectors()
            
            n_neighbors = min(20, len(self.wine_data))
            self.knn_model = NearestNeighbors(n_neighbors=n_neighbors, metric='euclidean')
            self.knn_model.fit(self.feature_vectors)
            self.id_to_idx_map = {wine['id']: i for i, wine in enumerate(self.wine_data)}
            
            print(f"✅ KNN 모델 학습 완료: {len(self.wine_data)}개 와인, {self.feature_vectors.shape[1]}차원")
            
        except Exception as e:
            logging.error(f"와인 데이터 로드 실패: {e}")
            raise
    
    def _create_feature_vector_simple(self, row: pd.Series, taste_data: Dict) -> np.ndarray:
        type_mapping = {
            'Dessert': 0, 'Fortified': 1, 'Red': 2,
            'Rosé': 3, 'Sparkling': 4, 'White': 5
        }
        type_vector = [0] * 6
        wine_type = row['type']
        if wine_type in type_mapping:
            type_vector[type_mapping[wine_type]] = 1
        else:
            type_vector[5] = 1
        
        price_normalized = 0.5
        abv = row['abv']
        abv_normalized = (abv - self.abv_min) / (self.abv_max - self.abv_min)
        abv_normalized = max(0, min(1, abv_normalized))
        rating = row['rating']
        rating_normalized = (rating - self.rating_min) / (self.rating_max - self.rating_min)
        rating_normalized = max(0, min(1, rating_normalized))
        
        taste_features = [
            taste_data['bold'] / 100.0, taste_data['sweet'] / 100.0,
            taste_data['acidic'] / 100.0, taste_data['tannic'] / 100.0,
            taste_data['fizzy'] / 100.0
        ]
        
        return np.array(type_vector + [price_normalized, abv_normalized, rating_normalized] + taste_features)
    
    def _update_feature_vectors(self):
        updated_vectors = []
        for wine in self.wine_data:
            try:
                price_log = np.log1p(wine['price'])
                price_normalized = self.price_scaler.transform([[price_log]])[0][0]
            except:
                price_normalized = 0.5
            
            feature_vector = wine['feature_vector'].copy()
            feature_vector[6] = price_normalized
            wine['feature_vector'] = feature_vector
            updated_vectors.append(feature_vector)
        self.feature_vectors = np.array(updated_vectors)
    
    def recommend_wines(self, preferences: Dict, k: int = 5) -> List[Dict]:
        if self.knn_model is None:
            self.load_wine_data()
        
        try:
            user_vector = self._create_user_vector(preferences)
            
            # 필터링 조건 추출
            filter_type = preferences.get('type')
            price_range = preferences.get('price_range')
            min_price = price_range.get('min_price') if price_range else None
            max_price = price_range.get('max_price') if price_range else None

            use_filter = filter_type or min_price is not None or max_price is not None

            if not use_filter:
                # CASE 1: 필터링 없을 때 - 기존 KNN 모델 사용
                distances, indices = self.knn_model.kneighbors(user_vector.reshape(1, -1), n_neighbors=min(k, len(self.wine_data)))
                final_indices = indices[0]
                final_distances = distances[0]
            else:
                # CASE 2: 필터링 있을 때 - CSV 데이터 직접 필터링 및 재정렬
                candidate_wines = []
                for i, wine in enumerate(self.wine_data):
                    type_match = not filter_type or wine['type'] == filter_type
                    min_price_match = min_price is None or wine['price'] >= min_price
                    max_price_match = max_price is None or wine['price'] <= max_price
                    if type_match and min_price_match and max_price_match:
                        candidate_wines.append((i, wine))
                
                if not candidate_wines:
                    return []

                candidate_indices_in_wine_data = [item[0] for item in candidate_wines]
                candidate_vectors = self.feature_vectors[candidate_indices_in_wine_data]
                
                distances_to_candidates = euclidean_distances(user_vector.reshape(1, -1), candidate_vectors)[0]
                
                num_results = min(k, len(distances_to_candidates))
                closest_candidate_indices = np.argsort(distances_to_candidates)[:num_results]
                
                final_indices = [candidate_indices_in_wine_data[i] for i in closest_candidate_indices]
                final_distances = [distances_to_candidates[i] for i in closest_candidate_indices]

            recommendations = []
            for i, (distance, idx) in enumerate(zip(final_distances, final_indices)):
                wine = self.wine_data[idx]
                similarity_score = 1 / (1 + distance)
                try:
                    vintage = int(wine['vintage'])
                except (ValueError, TypeError):
                    vintage = None
                
                recommendations.append({
                    'rank': i + 1, 'wine_id': wine['id'], 'name': wine['name'], 'type': wine['type'],
                    'vintage': vintage, 'country': wine['country'], 'region': wine['region'],
                    'winery': wine['winery'], 'price': wine['price'], 'rating': wine['rating'],
                    'abv': wine['abv'], 'description': str(wine['description'])[:200] + '...' if len(str(wine['description'])) > 200 else str(wine['description']),
                    'img_url': wine['img_url'], 'grapes': wine['grapes'],
                    'similarity_score': round(similarity_score, 3), 'distance': round(distance, 3)
                })
            
            return recommendations
            
        except Exception as e:
            logging.error(f"와인 추천 실패: {e}")
            return []
    
    def _create_user_vector(self, preferences: Dict) -> np.ndarray:
        type_mapping = {
            'Dessert': 0, 'Fortified': 1, 'Red': 2,
            'Rosé': 3, 'Sparkling': 4, 'White': 5
        }
        type_vector = [0] * 6
        llm_to_data_type_map = {
            'Dessert wine': 'Dessert', 'Fortified Wine': 'Fortified', 'Red wine': 'Red',
            'Rosé wine': 'Rosé', 'Sparkling wine': 'Sparkling', 'White wine': 'White'
        }
        wine_type_from_pref = preferences.get('type', 'White')
        final_wine_type = llm_to_data_type_map.get(wine_type_from_pref, wine_type_from_pref)
        if final_wine_type in type_mapping:
            type_vector[type_mapping[final_wine_type]] = 1
        else:
            type_vector[type_mapping['White']] = 1

        try:
            price = pd.to_numeric(preferences.get('price', 30000), errors='coerce')
            if pd.isna(price):
                price = 30000
            price_log = np.log1p(price)
            price_normalized = self.price_scaler.transform([[price_log]])[0][0]
        except:
            price_normalized = 0.5

        abv = preferences.get('abv', 13.0)
        abv_normalized = (abv - self.abv_min) / (self.abv_max - self.abv_min)
        abv_normalized = max(0, min(1, abv_normalized))
        rating = preferences.get('rating', 4.1)
        rating_normalized = (rating - self.rating_min) / (self.rating_max - self.rating_min)
        rating_normalized = max(0, min(1, rating_normalized))

        taste_features = [
            preferences.get('bold', 50) / 100.0, preferences.get('sweet', 50) / 100.0,
            preferences.get('acidic', 50) / 100.0, preferences.get('tannic', 50) / 100.0,
            preferences.get('fizzy', 5) / 100.0
        ]

        return np.array(type_vector + [price_normalized, abv_normalized, rating_normalized] + taste_features)
    
    def get_wine_stats(self) -> Dict:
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
        return self.knn_model is not None and self.feature_vectors is not None

    def initialize_model(self) -> Dict:
        try:
            self.load_wine_data()
            return {"status": "success", "message": "모델이 성공적으로 초기화되었습니다."}
        except Exception as e:
            logging.error(f"모델 초기화 실패: {e}")
            return {"status": "error", "message": str(e)}