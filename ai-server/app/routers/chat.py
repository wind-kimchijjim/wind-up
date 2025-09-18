from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel
from typing import List, Dict, Optional
from ..services.llm_service import LLMService  
from ..services.recommendation_service import RecommendationService
from ..services.wine_knn_evaluator import WineKnnEvaluator
import logging


router = APIRouter(prefix="/chat", tags=["chat"])

# 의존성 주입 함수
def get_recommendation_service(request: Request) -> RecommendationService:
    return request.app.state.recommendation_service

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    message: str
    context: Optional[List[ChatMessage]] = []

class ChatResponse(BaseModel):
    intent: str
    ai_response: str
    extracted_preferences: Optional[Dict] = None
    food_analysis: Optional[str] = None
    wine_analysis: Optional[str] = None
    food_suggestions: Optional[List[Dict]] = None
    knowledge_explanation: Optional[str] = None
    wine_connection: Optional[str] = None
    situation_analysis: Optional[str] = None
    wine_suggestion: Optional[str] = None
    needs_wine_recommendation: bool
    error: Optional[bool] = None

@router.post("/recommend")
async def get_wine_recommendation(request: ChatRequest, recommendation_service: RecommendationService = Depends(get_recommendation_service)):
    """통합 와인 추천 API (LLM + KNN)"""
    
    try:
        # ChatMessage를 Dict로 변환
        context_dict = [{"role": msg.role, "content": msg.content} for msg in request.context]
        
        # 통합 추천 서비스 실행
        result = recommendation_service.get_wine_recommendation(request.message, context_dict)
        
        return result
        
    except Exception as e:
        logging.error(f"와인 추천 실패: {e}")
        raise HTTPException(status_code=500, detail="와인 추천 중 오류가 발생했습니다.")

@router.get("/stats")
async def get_wine_stats(recommendation_service: RecommendationService = Depends(get_recommendation_service)):
    """와인 데이터베이스 통계 정보"""
    return recommendation_service.get_wine_stats()

@router.post("/initialize")
async def initialize_system(recommendation_service: RecommendationService = Depends(get_recommendation_service)):
    """KNN 모델 초기화"""
    return recommendation_service.initialize_knn_model()
@router.post("/test-accuracy")
async def test_knn_accuracy(
    recommendation_service: RecommendationService = Depends(get_recommendation_service)
):
    """KNN 모델 종합 평가"""
    try:
        evaluator = WineKnnEvaluator(recommendation_service.wine_knn_service)
        results = evaluator.evaluate_model(
            self_test_samples=50,
            similarity_samples=100,
            k=5
        )
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"평가 실패: {str(e)}")

@router.post("/quick-test")
async def quick_accuracy_test(
    recommendation_service: RecommendationService = Depends(get_recommendation_service)
):
    """빠른 성능 테스트"""
    try:
        evaluator = WineKnnEvaluator(recommendation_service.wine_knn_service)
        results = evaluator.quick_test(samples=20)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"테스트 실패: {str(e)}")

@router.get("/health")
async def health_check():
    """LLM 서비스 상태 확인"""
    try:
        llm_service = LLMService()
        return {"status": "healthy", "service": "LLM Service"}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}