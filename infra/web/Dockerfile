# Frontend (React + Vite) zbudowany do plików statycznych i serwowany przez Caddy,
# który przekazuje API do backendu. Kontekst budowania składa auto-update.sh:
# frontend/ z gałęzi frontendu + ten Dockerfile i Caddyfile.
FROM node:24-bookworm-slim AS build
WORKDIR /app
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
ENV VITE_API_BASE_URL=/api/v1
RUN npm run build

FROM caddy:2-alpine
COPY Caddyfile /etc/caddy/Caddyfile
COPY --from=build /app/dist /srv
