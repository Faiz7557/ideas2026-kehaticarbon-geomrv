"""FastAPI app: routers, error handlers, JSON request logging."""

import json
import logging
import time
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app import db
from app.config import get_settings
from app.errors import install_handlers
from app.routers import ai, alerts, auth, data, evidence, health, proposals, restoration, siting, wells

log = logging.getLogger("kc.api")


def create_app() -> FastAPI:
    get_settings.cache_clear()
    settings = get_settings()

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        db.open_pool(settings.database_url, settings.db_disable_prepare)
        try:
            yield
        finally:
            db.close_pool()

    app = FastAPI(title="KehatiCarbon GeoMRV API", version="0.1.0", lifespan=lifespan)
    app.state.login_limiter = auth.LoginLimiter(settings.login_rate_per_min)
    install_handlers(app)

    if settings.cors_list:
        app.add_middleware(
            CORSMiddleware, allow_origins=settings.cors_list, allow_credentials=True,
            allow_methods=["*"], allow_headers=["*"],
        )

    @app.middleware("http")
    async def access_log(request: Request, call_next):
        rid = request.headers.get("x-request-id") or uuid.uuid4().hex[:12]
        start = time.perf_counter()
        response = await call_next(request)
        response.headers["x-request-id"] = rid
        log.info(json.dumps({
            "rid": rid, "method": request.method, "path": request.url.path,
            "status": response.status_code, "ms": round((time.perf_counter() - start) * 1000, 1),
        }))
        return response

    app.include_router(health.router)
    app.include_router(auth.router)
    for r in (data.router, siting.router, proposals.router, wells.router, evidence.router, alerts.router, restoration.router, ai.router):
        app.include_router(r)
    return app


logging.basicConfig(level=logging.INFO, format="%(message)s")
