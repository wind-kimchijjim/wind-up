import numpy as np
import json
import random
from typing import Dict, List, Tuple, Any
from .wine_knn_service import WineKnnService

class WineKnnEvaluator:
    def __init__(self, wine_knn_service: WineKnnService):
        self.wine_knn_service = wine_knn_service
        self.wine_service = self.wine_knn_service

    def evaluate_model(self, self_test_samples=100, similarity_samples=100, k=10):
        print("🚀 KNN 모델 평가 시작...")
        
        # 모델 초기화 확인
        if not self.wine_knn_service.is_model_ready():
            print("... 모델이 준비되지 않았습니다. 초기화를 시도합니다.")
            init_result = self.wine_knn_service.initialize_model()
            if init_result["status"] != "success":
                print(f"❌ 모델 초기화 실패: {init_result['message']}")
                return
        
        print(f"✅ 모델 준비 완료. 샘플 사이즈: self_test={self_test_samples}, similarity={similarity_samples}, K: {k}")

        # 평가 실행
        self_recommendation_results = self._test_self_recommendation(self_test_samples, k)
        similarity_distribution_results = self._analyze_similarity_distribution(similarity_samples)
        feature_importance_results = self._analyze_feature_importance()

        # 결과 집계
        evaluation_summary = {
            "evaluation_parameters": {"self_test_samples": self_test_samples, "similarity_samples": similarity_samples, "k": k},
            "self_recommendation_test": self_recommendation_results,
            "similarity_distribution_analysis": similarity_distribution_results,
            "feature_importance": feature_importance_results
        }

        # 결과 저장
        output_path = "knn_evaluation_report.json"
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(evaluation_summary, f, indent=4, ensure_ascii=False)

        print(f"✅ 평가 완료! 보고서가 '{output_path}'에 저장되었습니다.")
        return evaluation_summary

    def quick_test(self, samples=20, k=5):
        print(f"🚀 빠른 성능 테스트 시작 (샘플: {samples}, K: {k})...")
        if not self.wine_knn_service.is_model_ready():
            self.wine_knn_service.initialize_model()
        
        results = self._test_self_recommendation(samples, k)
        print("✅ 빠른 테스트 완료!")
        return results

    def _wine_to_preferences(self, wine: Dict) -> Dict:
        """와인 객체를 선호도 사전으로 변환 (안전성 강화)"""
        return {
            "type": wine.get("type"),
            "price": wine.get("price"),
            "abv": wine.get("abv"),
            "rating": wine.get("rating"),
            "light_bold": wine.get("light_bold", 50),
            "dry_sweet": wine.get("dry_sweet", 50),
            "soft_acidic": wine.get("soft_acidic", 50),
            "smooth_tannic": wine.get("smooth_tannic", 50),
            "gentle_fizzy": wine.get("gentle_fizzy", 5),
        }
    
    def _safe_float(self, value: Any) -> float:
        """JSON 직렬화 안전한 float 변환"""
        if isinstance(value, (int, float)):
            if np.isnan(value) or np.isinf(value):
                return 0.0
            return float(value)
        return 0.0
    
    def _safe_stats(self, values: List[float]) -> Dict:
        """안전한 통계 계산"""
        if not values:
            return {
                'mean': 0.0, 'median': 0.0, 'std': 0.0,
                'min': 0.0, 'max': 0.0
            }
        
        # NaN, inf 제거
        clean_values = [v for v in values if np.isfinite(v)]
        if not clean_values:
            return {
                'mean': 0.0, 'median': 0.0, 'std': 0.0,
                'min': 0.0, 'max': 0.0
            }
        
        return {
            'mean': self._safe_float(np.mean(clean_values)),
            'median': self._safe_float(np.median(clean_values)),
            'std': self._safe_float(np.std(clean_values)),
            'min': self._safe_float(np.min(clean_values)),
            'max': self._safe_float(np.max(clean_values))
        }
    
    def _test_self_recommendation(self, sample_size: int, k: int) -> Dict:
        """자기 추천 정확도 테스트 - 안전 처리 버전"""
        test_indices = random.sample(
            range(len(self.wine_service.wine_data)), 
            min(sample_size, len(self.wine_service.wine_data))
        )
        
        metrics = {
            'top_k_hits': 0,
            'top_1_hits': 0,
            'type_matches': 0,
            'rank_sum': 0,
            'similarity_scores': []
        }
        
        for i, test_idx in enumerate(test_indices):
            test_wine = self.wine_service.wine_data[test_idx]
            preferences = self._wine_to_preferences(test_wine)
            
            try:
                recommendations = self.wine_service.recommend_wines(preferences, k=k)
                
                if recommendations:
                    recommended_ids = [rec['wine_id'] for rec in recommendations]
                    
                    if test_wine['id'] in recommended_ids:
                        metrics['top_k_hits'] += 1
                        rank = recommended_ids.index(test_wine['id']) + 1
                        metrics['rank_sum'] += rank
                        
                        if rank == 1:
                            metrics['top_1_hits'] += 1
                    
                    if recommendations[0]['type'] == test_wine['type']:
                        metrics['type_matches'] += 1
                    
                    # 안전한 유사도 점수 수집
                    for rec in recommendations:
                        score = rec.get('similarity_score', 0)
                        if np.isfinite(score):
                            metrics['similarity_scores'].append(score)
                            
            except Exception as e:
                print(f"추천 실패 (인덱스 {test_idx}): {e}")
                continue
            
            if (i + 1) % 20 == 0:
                print(f"  진행률: {i+1}/{len(test_indices)}")
        
        total_tests = len(test_indices)
        avg_rank = self._safe_float(metrics['rank_sum'] / max(metrics['top_k_hits'], 1))
        
        return {
            'top_k_accuracy': self._safe_float(metrics['top_k_hits'] / total_tests),
            'top_1_accuracy': self._safe_float(metrics['top_1_hits'] / total_tests),
            'type_accuracy': self._safe_float(metrics['type_matches'] / total_tests),
            'average_rank_when_found': avg_rank,
            'average_similarity': self._safe_float(np.mean(metrics['similarity_scores']) if metrics['similarity_scores'] else 0),
            'similarity_std': self._safe_float(np.std(metrics['similarity_scores']) if metrics['similarity_scores'] else 0),
            'total_tests': total_tests
        }
    
    def _analyze_similarity_distribution(self, sample_size: int) -> Dict:
        """유사도 점수 분포 분석 - 안전 처리 버전"""
        similarities = []
        distances = []
        
        wine_types = ['White wine', 'Red wine', 'Sparkling wine', 'Rose wine']
        
        for _ in range(sample_size):
            try:
                preferences = {
                    'type': random.choice(wine_types),
                    'price': random.randint(10000, 100000),
                    'abv': random.uniform(8, 15),
                    'rating': random.uniform(3.5, 4.5),
                    'light_bold': random.randint(20, 80),
                    'dry_sweet': random.randint(20, 80),
                    'soft_acidic': random.randint(30, 70),
                    'smooth_tannic': random.randint(20, 70),
                    'gentle_fizzy': random.randint(5, 20)
                }
                
                recommendations = self.wine_service.recommend_wines(preferences, k=10)
                if recommendations:
                    for rec in recommendations:
                        sim_score = rec.get('similarity_score', 0)
                        distance = rec.get('distance', 0)
                        
                        if np.isfinite(sim_score):
                            similarities.append(sim_score)
                        if np.isfinite(distance):
                            distances.append(distance)
                            
            except Exception as e:
                print(f"유사도 분석 중 오류: {e}")
                continue
        
        similarity_stats = self._safe_stats(similarities)
        distance_stats = self._safe_stats(distances)
        
        # 백분위수 안전 계산
        if similarities:
            clean_sims = [s for s in similarities if np.isfinite(s)]
            if clean_sims:
                similarity_stats['percentiles'] = {
                    '25th': self._safe_float(np.percentile(clean_sims, 25)),
                    '75th': self._safe_float(np.percentile(clean_sims, 75)),
                    '90th': self._safe_float(np.percentile(clean_sims, 90))
                }
            else:
                similarity_stats['percentiles'] = {'25th': 0.0, '75th': 0.0, '90th': 0.0}
        
        return {
            'similarity_stats': similarity_stats,
            'distance_stats': distance_stats,
            'sample_count': len(similarities)
        }
    
    def _analyze_feature_importance(self) -> Dict:
        """특성별 영향도 분석 - 안전 처리 버전"""
        if self.wine_service.feature_vectors is None:
            return {"error": "특성 벡터가 없음"}
        
        try:
            feature_names = [
                'dessert_type', 'fortified_type', 'red_type', 'rose_type', 
                'sparkling_type', 'white_type', 'price', 'abv', 'rating',
                'light_bold', 'dry_sweet', 'soft_acidic', 'smooth_tannic', 'gentle_fizzy'
            ]
            
            variances = np.var(self.wine_service.feature_vectors, axis=0)
            total_variance = np.sum(variances)
            
            feature_importance = {}
            for i, (name, variance) in enumerate(zip(feature_names, variances)):
                feature_importance[name] = {
                    'variance': self._safe_float(variance),
                    'normalized_importance': self._safe_float(variance / total_variance if total_variance > 0 else 0)
                }
            
            return feature_importance
            
        except Exception as e:
            return {"error": f"특성 분석 실패: {str(e)}"}

if __name__ == '__main__':
    # WineKnnService 인스턴스 생성
    wine_knn_service = WineKnnService()
    
    # WineKnnEvaluator 인스턴스 생성 및 서비스 주입
    evaluator = WineKnnEvaluator(wine_knn_service)
    
    # 평가 실행
    evaluator.evaluate_model()