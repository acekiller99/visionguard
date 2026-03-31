from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.alerts import alerts_router, notifications_router
from app.api.v1.analytics import router as analytics_router
from app.api.v1.auth import router as auth_router
from app.api.v1.cameras import router as cameras_router
from app.api.v1.events import router as events_router
from app.api.v1.system import router as system_router
from app.api.v1.zones import router as zones_router
from app.core.config import get_settings

settings = get_settings()


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="VisionGuard — Visual Analysis Platform (CCTV / Webcam AI)",
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # API v1 routes
    prefix = "/api/v1"
    app.include_router(auth_router, prefix=prefix)
    app.include_router(cameras_router, prefix=prefix)
    app.include_router(zones_router, prefix=prefix)
    app.include_router(events_router, prefix=prefix)
    app.include_router(alerts_router, prefix=prefix)
    app.include_router(notifications_router, prefix=prefix)
    app.include_router(analytics_router, prefix=prefix)
    app.include_router(system_router, prefix=prefix)

    return app


app = create_app()
