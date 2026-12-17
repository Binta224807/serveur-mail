# =============================================================================
# Nginx production — build le frontend Vue puis sert les fichiers statiques.
#   Stage 1 : npm ci + vite build -> /app/dist
#   Stage 2 : nginx alpine avec prod.conf + dist dans /srv/frontend
# TLS : certificats montés à l'exécution dans /etc/nginx/certs/
# =============================================================================

FROM node:22-alpine AS frontend-build
WORKDIR /app
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM nginx:1.27-alpine
COPY infrastructure/nginx/prod.conf /etc/nginx/conf.d/default.conf
COPY --from=frontend-build /app/dist /srv/frontend
