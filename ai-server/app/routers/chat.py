from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Dict, Optional
from ..services.llm_service import LLMService  # 상대 임포트
import logging


router = APIRouter(prefix="/chat", tags=["chat"])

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

@router.post("/test", response_model=ChatResponse)
async def test_llm_service(request: ChatRequest):
    """LLM 서비스 테스트용 엔드포인트"""
    
    try:
        llm_service = LLMService()
        
        # ChatMessage를 Dict로 변환
        context_dict = [{"role": msg.role, "content": msg.content} for msg in request.context]
        
        # LLM 처리
        result = llm_service.process_user_message(request.message, context_dict)
        
        return ChatResponse(**result)
        
    except ValueError as e:
        # 환경변수 설정 오류
        raise HTTPException(status_code=500, detail=f"설정 오류: {str(e)}")
    except Exception as e:
        logging.error(f"LLM 처리 실패: {e}")
        raise HTTPException(status_code=500, detail="LLM 처리 중 오류가 발생했습니다.")

@router.get("/health")
async def health_check():
    """LLM 서비스 상태 확인"""
    try:
        llm_service = LLMService()
        return {"status": "healthy", "service": "LLM Service"}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}