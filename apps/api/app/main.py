"""FastAPI application entrypoint.

Uses an app-factory function rather than a module-level `app = FastAPI()`
so tests can construct isolated instances (e.g. with overridden settings)
without import-order side effects.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.routes.catalog import brands_router, categories_router
from app.api.v1.routes.catalog import router as products_router
from app.api.v1.routes.health import router as health_router
from app.api.v1.routes.recommendations import router as recommendations_router
from app.api.v1.routes.style import router as style_router
from app.core.config import get_settings
from app.core.errors import register_exception_handlers
from app.core.logging import configure_logging


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging()

    app = FastAPI(
        title="StyleSense AI API",
        description="Backend service for StyleSense AI.",
        version="0.0.0",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)

    # v1 routes. As the surface grows (Sprint 4+), each domain gets its own
    # router in app/api/v1/routes/ and is included here — main.py stays a
    # wiring file, never a place logic accumulates.
    app.include_router(health_router, prefix="/api/v1")
    app.include_router(products_router, prefix="/api/v1")
    app.include_router(categories_router, prefix="/api/v1")
    app.include_router(brands_router, prefix="/api/v1")
    app.include_router(recommendations_router, prefix="/api/v1")
    app.include_router(style_router, prefix="/api/v1")

    # The bare, unversioned /health path is also exposed: infrastructure
    # tooling (Docker healthchecks, uptime probes, load balancers) should
    # never have to know about API versioning.
    app.include_router(health_router)

    return app


app = create_app()
