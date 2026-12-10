# 1단계: Vite 로 정적 파일 빌드
FROM node:22 AS build

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

# API 는 같은 주소의 /api 로 보내므로 기본값은 빈 값
ARG VITE_SERVER_API_URL=""
ARG VITE_GOOGLE_CLIENT_ID=""
ENV VITE_SERVER_API_URL=$VITE_SERVER_API_URL \
    VITE_GOOGLE_CLIENT_ID=$VITE_GOOGLE_CLIENT_ID
RUN npm run build

# 2단계: nginx 로 정적 파일만 서빙 (node · 소스는 최종 이미지에 안 들어감)
FROM nginx:stable-alpine

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80
