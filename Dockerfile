FROM node:22-alpine AS frontend-build
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim AS app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app

COPY pyproject.toml README.md ./
COPY src/ ./src/
COPY migrations/ ./migrations/
COPY alembic.ini ./
COPY data/public_railway_national_snapshot.json.gz ./data/public_railway_national_snapshot.json.gz
COPY scripts/container_start.py ./scripts/container_start.py
RUN python -m pip install --no-cache-dir .

COPY --from=frontend-build /frontend/dist ./frontend/dist

EXPOSE 8000
CMD ["python", "scripts/container_start.py"]
