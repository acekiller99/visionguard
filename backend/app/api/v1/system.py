from fastapi import APIRouter

from app.core.config import get_settings
from app.schemas.schemas import HealthResponse

router = APIRouter(tags=["system"])

settings = get_settings()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(status="ok", version=settings.APP_VERSION)


@router.get("/system/status")
async def system_status():
    import platform
    import psutil

    cpu_percent = psutil.cpu_percent(interval=0.1)
    memory = psutil.virtual_memory()

    return {
        "platform": platform.system(),
        "cpu_percent": cpu_percent,
        "memory_total_gb": round(memory.total / (1024**3), 2),
        "memory_used_gb": round(memory.used / (1024**3), 2),
        "memory_percent": memory.percent,
    }


@router.get("/system/models")
async def list_models():
    return {
        "available_models": [
            {
                "name": "yolo-nas-s",
                "description": "YOLO-NAS Small — Apache 2.0, good balance",
                "params": "12.2M",
                "license": "Apache-2.0",
            },
            {
                "name": "yolo-nas-m",
                "description": "YOLO-NAS Medium — better accuracy, slower",
                "params": "31.9M",
                "license": "Apache-2.0",
            },
            {
                "name": "yolo-nas-l",
                "description": "YOLO-NAS Large — best accuracy, slowest",
                "params": "44.5M",
                "license": "Apache-2.0",
            },
            {
                "name": "yolov8n",
                "description": "YOLOv8 Nano — fastest, lower accuracy",
                "params": "3.2M",
                "license": "AGPL-3.0",
            },
            {
                "name": "yolov8s",
                "description": "YOLOv8 Small — good speed/accuracy",
                "params": "11.2M",
                "license": "AGPL-3.0",
            },
        ],
        "default_model": settings.DEFAULT_MODEL,
    }
