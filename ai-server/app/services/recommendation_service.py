from typing import Dict, List, Optional
from .llm_service import LLMService
from .wine_knn_service import WineKnnService
import logging

class RecommendationService:
    def __init__(self):
        self.llm_service = LLMService()
        self.wine_knn_service = WineKnnService()
        
    def get_wine_recommendation(self, message: str, context: List[Dict]) -> Dict:
        """통합 와인 추천 서비스 - LLM + KNN"""
        
        try:
            # 1단계: LLM으로 의도 파악 및 특성 추출
            llm_result = self.llm_service.process_user_message(message, context)
            
            # 2단계: 와인 추천이 필요한 경우 KNN 실행
            if llm_result.get('needs_wine_recommendation', False):
                preferences = llm_result.get('extracted_preferences')
                
                # LLM이 'null' 문자열을 반환하는 경우를 실제 None으로 변환
                if preferences and preferences.get('type') == 'null':
                    preferences['type'] = None
                
                if preferences:
                    try:
                        # KNN 모델로 와인 추천
                        wine_recommendations = self.wine_knn_service.recommend_wines(preferences, k=4)
                        llm_result['wine_recommendations'] = wine_recommendations
                        llm_result['recommendation_count'] = len(wine_recommendations)
                        
                        # 추천 성공 시 응답 메시지 보강
                        if wine_recommendations:
                            llm_result['ai_response'] = self._enhance_response_with_recommendations(
                                llm_result.get('ai_response', ''), 
                                wine_recommendations
                            )
                        else:
                            # 추천 실패 시 대안 제시
                            llm_result['ai_response'] = "흠, 그 조건에 꼭 맞는 와인은 아쉽게도 찾지 못했습니다.<br>괜찮으시다면 조건을 조금 완화하여, 가장 비슷한 와인을 찾아봐 드릴까요?<br>**저 존햄도 완벽한 추천을 위해선 가끔 타협이 필요하답니다.**"
                        
                    except Exception as e:
                        logging.error(f"KNN 추천 실패: {e}")
                        llm_result['wine_recommendations'] = []
                        llm_result['recommendation_count'] = 0
                        llm_result['knn_error'] = str(e)
                else:
                    llm_result['wine_recommendations'] = []
                    llm_result['recommendation_count'] = 0
                    llm_result['error_message'] = "와인 특성을 추출할 수 없었습니다."
            
            return llm_result
            
        except Exception as e:
            logging.error(f"통합 추천 서비스 실패: {e}")
            return {
                'intent': 'general_to_wine',
                'ai_response': '죄송합니다. 추천 중 오류가 발생했습니다. 다시 시도해주세요.',
                'needs_wine_recommendation': False,
                'error': True,
                'error_message': str(e)
            }
    
    def _enhance_response_with_recommendations(self, original_response: str, recommendations: List[Dict]) -> str:
        """추천 결과를 바탕으로 응답 메시지 보강"""
        
        if not recommendations:
            return original_response
        
        # 최고 추천 와인 정보
        top_wine = recommendations[0]
        
        enhanced_response = f"{original_response}\n\n"
        # enhanced_response += f"저 존햄이 가장 추천드리는 와인은 '{top_wine['name']}'입니다. "
        # enhanced_response += f"{top_wine['country']} {top_wine['region']}의 {top_wine['winery']}에서 만든 와인으로, "
        # enhanced_response += f"가격은 {top_wine['price']:,}원, 평점 {top_wine['rating']}점입니다."
        
        # 추가 옵션이 있다면 안내
        # if len(recommendations) > 1:
        #     enhanced_response += f"\n\n비슷한 스타일의 다른 와인 {len(recommendations)-1}개도 함께 추천드려요!"
        
        return enhanced_response
    
    def get_wine_stats(self) -> Dict:
        """와인 데이터베이스 통계 정보"""
        try:
            return self.wine_knn_service.get_wine_stats()
        except Exception as e:
            logging.error(f"통계 정보 조회 실패: {e}")
            return {'error': str(e)}
    
    def initialize_knn_model(self) -> Dict:
        """KNN 모델 초기화 (서버 시작시 호출)"""
        try:
            self.wine_knn_service.load_wine_data()
            stats = self.wine_knn_service.get_wine_stats()
            return {
                'status': 'success',
                'message': f"KNN 모델 초기화 완료: {stats.get('total_wines', 0)}개 와인 데이터 로드",
                'stats': stats
            }
        except Exception as e:
            logging.error(f"KNN 모델 초기화 실패: {e}")
            return {
                'status': 'error',
                'message': f"KNN 모델 초기화 실패: {str(e)}",
                'error': str(e)
            }
    
    def test_integration(self, test_message: str = "해변에서 마실 화이트와인 추천해줘") -> Dict:
        """LLM + KNN 통합 테스트"""
        try:
            result = self.get_wine_recommendation(test_message, [])
            
            # 테스트 결과 요약
            test_summary = {
                'test_message': test_message,
                'llm_intent': result.get('intent'),
                'llm_success': 'ai_response' in result,
                'preferences_extracted': result.get('extracted_preferences') is not None,
                'knn_called': result.get('needs_wine_recommendation', False),
                'recommendations_count': result.get('recommendation_count', 0),
                'integration_success': (
                    result.get('recommendation_count', 0) > 0 
                    if result.get('needs_wine_recommendation') 
                    else True
                ),
                'full_result': result
            }
            
            return test_summary
            
        except Exception as e:
            logging.error(f"통합 테스트 실패: {e}")
            return {
                'test_message': test_message,
                'integration_success': False,
                'error': str(e)
            }