# Python 애플리케이션 Dockerfile
FROM python:3.12-slim

# 작업 디렉토리 설정
WORKDIR /app

# 시스템 의존성 설치
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# uv 설치
RUN pip install uv

# 프로젝트 파일 복사
COPY pyproject.toml .
COPY uv.lock* ./

# 의존성 설치
RUN uv sync --frozen

# 소스 코드 복사
COPY . .

# 엔트리포인트 스크립트에 실행 권한 부여
RUN chmod +x scripts/entrypoint.sh

# 환경 변수 설정
ENV FUSEKI_HOST=fuseki
ENV FUSEKI_PORT=3030
ENV FUSEKI_DATASET=music-copyright

# 엔트리포인트
ENTRYPOINT ["scripts/entrypoint.sh"]
