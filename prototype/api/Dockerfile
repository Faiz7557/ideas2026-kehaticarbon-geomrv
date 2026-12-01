# Build context: prototype/ (so db/ migrations and seeds ship with the API for reset-demo).
FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy PYTHONUNBUFFERED=1 \
    SEED_DIR=/srv/db/seed MIGRATIONS_DIR=/srv/db/migrations

WORKDIR /srv
COPY api/pyproject.toml api/uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY api/app ./app
COPY api/scripts ./scripts
COPY db ./db

RUN useradd --create-home kc
USER kc

ENV PORT=8000
EXPOSE 8000
CMD ["sh", "-c", "/srv/.venv/bin/uvicorn --factory app.main:create_app --host 0.0.0.0 --port ${PORT} --proxy-headers --forwarded-allow-ips='*'"]
