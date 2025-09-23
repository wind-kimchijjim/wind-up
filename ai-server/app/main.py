import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv
from contextlib import asynccontextmanager
from .routers import chat
from .routers import wine_recommendation as wine_reco_router

from .services.recommendation_service import RecommendationService
from .services.llm_service import LLMService  

from app.database import create_tables
# from routers.wine import router as wine_router
# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 환경변수 로드
load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 시작할 때 실행되는 코드
    print("🍷 Wine AI Server가 시작되었습니다!")
    host = os.getenv("API_HOST", "0.0.0.0")
    port = os.getenv("API_PORT", "8001")
    print(f"📖 API 문서: http://{host}:{port}/docs")

    # RecommendationService 인스턴스 생성 및 앱 상태에 저장
    recommendation_service = RecommendationService()
    app.state.recommendation_service = recommendation_service

    llm_service = LLMService()
    app.state.llm_service = llm_service

    # 데이터베이스 테이블 생성
    try:
        create_tables()
        logger.info("✅ 데이터베이스 테이블 생성/확인 완료")
    except Exception as e:
        logger.error(f"❌ 데이터베이스 초기화 실패: {e}")
        raise e
    
    try:
        print("🍷 와인 추천 시스템 초기화 중...")
        result = app.state.recommendation_service.initialize_knn_model()
        
        if result['status'] == 'success':
            print(f"✅ {result['message']}")
        else:
            print(f"❌ KNN 모델 초기화 실패: {result['message']}")
    except Exception as e:
        print(f"❌ 시스템 초기화 중 오류: {e}")
        logger.error(f"Startup 초기화 실패: {e}")
    
   
    yield  # 서버 실행 중
    
    # 종료할 때 실행되는 코드
    print("👋 Wine AI Server가 종료됩니다.")

# FastAPI 애플리케이션 생성
app = FastAPI(
    title="Wine AI Recommendation Server",
    description="와인 추천을 위한 AI 서버",
    version="1.0.0",
    docs_url="/docs",  # Swagger UI
    redoc_url="/redoc",  # ReDoc
    lifespan=lifespan  # 새로운 lifespan 방식
)

# CORS 설정 
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 개발용 - 나중에 구체적인 도메인으로 변경
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(wine_reco_router.router)


# 루트 엔드포인트
@app.get("/")
async def root():
    return {
        "message": "Hello Wine AI!",
        "status": "서버가 정상적으로 실행 중입니다 🍷",
        "version": "1.0.0"
    }

# 헬스체크 엔드포인트
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "Wine AI Server"
    }


if __name__ == "__main__":
    import uvicorn
    
    # 환경변수에서 호스트와 포트 가져오기
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", 8001))
    
    print(f"🍷 Wine AI Server 시작: http://{host}:{port}")
    uvicorn.run(app, host=host, port=port)