 
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv
from contextlib import asynccontextmanager

# 환경변수 로드
load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 시작할 때 실행되는 코드
    print("🍷 Wine AI Server가 시작되었습니다!")
    host = os.getenv("API_HOST", "0.0.0.0")
    port = os.getenv("API_PORT", "8001")
    print(f"📖 API 문서: http://{host}:{port}/docs")
    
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