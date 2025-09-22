# --- build stage: Vue 빌드 ---
FROM node:22.19-alpine AS build
WORKDIR /app

# 의존성 설치
COPY package*.json ./
RUN npm ci

# 소스 복사 & 빌드
COPY . .
RUN npm run build

# --- runtime stage: Nginx로 정적 서빙 + /api 프록시 ---
FROM nginx:1.27-alpine
# 빌드 산출물 배치
COPY --from=build /app/dist/ /usr/share/nginx/html/
# Nginx 설정 (SPA 라우팅 + /api 프록시)
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
