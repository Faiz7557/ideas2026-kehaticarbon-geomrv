# Hugging Face Space (Docker SDK) for the KehatiCarbon API. The Space repo holds only this file and README.md;
# the build clones the public GitHub repo, so "Factory rebuild" in the Space settings deploys the latest main.
FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /usr/local/bin/uv

ARG REPO=https://github.com/Faiz7557/ideas2026-kehaticarbon-geomrv
ARG REF=main
RUN git clone --depth 1 --branch ${REF} ${REPO} /src

ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy PYTHONUNBUFFERED=1 \
    SEED_DIR=/srv/db/seed MIGRATIONS_DIR=/srv/db/migrations PORT=7860

WORKDIR /srv
RUN cp /src/prototype/api/pyproject.toml /src/prototype/api/uv.lock ./ \
 && uv sync --frozen --no-dev --no-install-project \
 && cp -r /src/prototype/api/app ./app && cp -r /src/prototype/api/scripts ./scripts && cp -r /src/prototype/db ./db \
 && rm -rf /src

RUN useradd -m -u 1000 user && chown -R user /srv
USER user

EXPOSE 7860
CMD ["sh", "-c", "/srv/.venv/bin/uvicorn --factory app.main:create_app --host 0.0.0.0 --port ${PORT} --proxy-headers --forwarded-allow-ips='*'"]
