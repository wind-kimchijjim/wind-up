# ---- Build stage ----
FROM eclipse-temurin:17-jdk AS build
WORKDIR /app

# 1) Gradle Wrapper 및 스크립트 복사
COPY gradlew gradlew
COPY gradle  gradle
COPY settings.gradle build.gradle ./
RUN chmod +x gradlew

# 2) 소스 복사 후 빌드
COPY src src
RUN ./gradlew --no-daemon bootJar -x test

# ---- Runtime stage ----
FROM eclipse-temurin:17-jre
WORKDIR /app
ENV TZ=Asia/Seoul

# 3) 산출물만 복사
COPY --from=build /app/build/libs/*.jar app.jar

# 4) 실행 엔트리포인트
EXPOSE 8080
ENTRYPOINT ["java","-jar","app.jar"]
