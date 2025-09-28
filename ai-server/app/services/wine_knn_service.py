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
        
        self.abv_min = 0.5
        self.abv_max = 22.0
        self.rating_min = 2.7
        self.rating_max = 4.9
        
    def load_wine_data(self):
        try:
            df = pd.read_csv(self.csv_path, encoding='utf-8')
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

    def _get_prototype_prefs(self, wine_type: str) -> Dict:
        if wine_type == 'Red':
            return {'type': 'Red', 'price': 30000, 'abv': 13.5, 'rating': 3.8, 'bold': 60, 'sweet': 20, 'acidic': 50, 'tannic': 50, 'fizzy': 0}
        elif wine_type == 'White':
            return {'type': 'White', 'price': 25000, 'abv': 12.5, 'rating': 3.8, 'bold': 20, 'sweet': 20, 'acidic': 70, 'tannic': 10, 'fizzy': 0}
        elif wine_type == 'Sparkling':
            return {'type': 'Sparkling', 'price': 35000, 'abv': 12.0, 'rating': 3.9, 'bold': 20, 'sweet': 40, 'acidic': 70, 'tannic': 10, 'fizzy': 70}
        elif wine_type == 'Rosé':
            return {'type': 'Rosé', 'price': 28000, 'abv': 12.5, 'rating': 3.7, 'bold': 25, 'sweet': 30, 'acidic': 60, 'tannic': 15, 'fizzy': 0}
        return {}

    def _create_feature_vector_simple(self, row: pd.Series, taste_data: Dict) -> np.ndarray:
        type_mapping = {'Dessert': 0, 'Fortified': 1, 'Red': 2, 'Rosé': 3, 'Sparkling': 4, 'White': 5}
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
        taste_features = [taste_data['bold']/100.0, taste_data['sweet']/100.0, taste_data['acidic']/100.0, taste_data['tannic']/100.0, taste_data['fizzy']/100.0]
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

    def recommend_wines(self, preferences: Dict, k: int = 4) -> List[Dict]:
        if self.knn_model is None: self.load_wine_data()
        try:
            user_vector = self._create_user_vector(preferences)
            filter_type = preferences.get('type')
            price_range = preferences.get('price_range')
            min_price = price_range.get('min_price') if price_range else None
            max_price = price_range.get('max_price') if price_range else None
            abv_range = preferences.get('abv_range')
            min_abv = abv_range.get('min_abv') if abv_range else None
            max_abv = abv_range.get('max_abv') if abv_range else None

            initial_candidates = []
            for i, wine in enumerate(self.wine_data):
                min_price_match = min_price is None or wine['price'] >= min_price
                max_price_match = max_price is None or wine['price'] <= max_price
                min_abv_match = min_abv is None or wine['abv'] >= min_abv
                max_abv_match = max_abv is None or wine['abv'] <= max_abv
                if min_price_match and max_price_match and min_abv_match and max_abv_match:
                    initial_candidates.append((i, wine))

            if not initial_candidates: return []

            final_indices, final_distances = [], []
            if filter_type:
                final_candidates = [c for c in initial_candidates if c[1]['type'] == filter_type]
                if not final_candidates: return []
                
                candidate_indices = [c[0] for c in final_candidates]
                candidate_vectors = self.feature_vectors[candidate_indices]
                distances = euclidean_distances(user_vector.reshape(1, -1), candidate_vectors)[0]
                num_results = min(k, len(distances))
                closest_indices = np.argsort(distances)[:num_results]
                final_indices = [candidate_indices[i] for i in closest_indices]
                final_distances = [distances[i] for i in closest_indices]
            else:
                diverse_results = {}
                target_types = ['Red', 'White', 'Sparkling', 'Rosé']
                for type_to_search in target_types:
                    proto_prefs = self._get_prototype_prefs(type_to_search)
                    proto_vector = self._create_user_vector(proto_prefs)
                    
                    type_specific_candidates = [c for c in initial_candidates if c[1]['type'] == type_to_search]
                    if not type_specific_candidates: continue

                    candidate_indices = [c[0] for c in type_specific_candidates]
                    candidate_vectors = self.feature_vectors[candidate_indices]
                    distances = euclidean_distances(proto_vector.reshape(1, -1), candidate_vectors)[0]
                    
                    closest_idx_in_candidates = np.argsort(distances)[0]
                    original_wine_idx = candidate_indices[closest_idx_in_candidates]
                    distance_val = distances[closest_idx_in_candidates]
                    
                    if original_wine_idx not in diverse_results:
                        diverse_results[original_wine_idx] = distance_val
                
                sorted_diverse_results = sorted(diverse_results.items(), key=lambda item: item[1])
                num_results = min(k, len(sorted_diverse_results))
                top_results = sorted_diverse_results[:num_results]
                final_indices = [item[0] for item in top_results]
                final_distances = [item[1] for item in top_results]

            recommendations = []
            for i, (distance, idx) in enumerate(zip(final_distances, final_indices)):
                wine = self.wine_data[idx]
                similarity_score = 1 / (1 + distance)
                try: vintage = int(wine['vintage'])
                except (ValueError, TypeError): vintage = None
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
        type_mapping = {'Dessert': 0, 'Fortified': 1, 'Red': 2, 'Rosé': 3, 'Sparkling': 4, 'White': 5}
        num_types = len(type_mapping)
        wine_type_from_pref = preferences.get('type')
        if wine_type_from_pref is None:
            type_vector = [1/num_types] * num_types
        else:
            type_vector = [0] * num_types
            llm_to_data_type_map = {
                'Dessert wine': 'Dessert', 'Fortified Wine': 'Fortified', 'Red wine': 'Red',
                'Rosé wine': 'Rosé', 'Sparkling wine': 'Sparkling', 'White wine': 'White'
            }
            final_wine_type = llm_to_data_type_map.get(wine_type_from_pref, wine_type_from_pref)
            if final_wine_type in type_mapping:
                type_vector[type_mapping[final_wine_type]] = 1
            else:
                type_vector = [1/num_types] * num_types
        try:
            price = pd.to_numeric(preferences.get('price', 30000), errors='coerce')
            if pd.isna(price): price = 30000
            price_log = np.log1p(price)
            price_normalized = self.price_scaler.transform([[price_log]])[0][0]
        except: price_normalized = 0.5
        abv = preferences.get('abv', 13.0)
        abv_normalized = (abv - self.abv_min) / (self.abv_max - self.abv_min)
        abv_normalized = max(0, min(1, abv_normalized))
        rating = preferences.get('rating', 4.1)
        rating_normalized = (rating - self.rating_min) / (self.rating_max - self.rating_min)
        rating_normalized = max(0, min(1, rating_normalized))
        taste_features = [
            preferences.get('bold', 50)/100.0, preferences.get('sweet', 50)/100.0,
            preferences.get('acidic', 50)/100.0, preferences.get('tannic', 50)/100.0,
            preferences.get('fizzy', 5)/100.0
        ]
        return np.array(type_vector + [price_normalized, abv_normalized, rating_normalized] + taste_features)

    def get_wine_stats(self) -> Dict:
        if not self.wine_data: return {}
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