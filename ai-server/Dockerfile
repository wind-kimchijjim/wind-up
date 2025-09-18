FROM python:3.11-slim

# 타임존
ENV TZ=Asia/Seoul
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential curl && \
    ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 의존성
COPY app/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r app/requirements.txt

# 앱 소스
COPY . /app

# 컨테이너 내부 포트
EXPOSE 8001

# .env에서 API_HOST, API_PORT 읽는 구조(당신 코드에 이미 있음)
# 기본값: 0.0.0.0:8001
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001", "--workers", "2"]