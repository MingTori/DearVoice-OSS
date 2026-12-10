FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# mysqlclient 빌드에 필요한 패키지 + 음성 변환용 ffmpeg
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential default-libmysqlclient-dev pkg-config ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# 의존성을 먼저 설치해서 코드만 바뀔 때는 캐시를 재사용
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# root 가 아닌 사용자로 실행
RUN useradd -m appuser && chown -R appuser /app
USER appuser

EXPOSE 8000

# STT 요청이 오래 걸릴 수 있어 timeout 을 넉넉하게
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--timeout", "150"]
