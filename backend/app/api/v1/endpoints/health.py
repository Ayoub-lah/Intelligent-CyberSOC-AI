from datetime import datetime, timezone

from fastapi import APIRouter

from backend.app.core.config import settings
from backend.app.schemas.health import HealthResponse


router = APIRouter(tags=["System"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Check application health"
)
def health_check():

    return HealthResponse(
        status="healthy",
        service=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.APP_ENV,
        timestamp=datetime.now(timezone.utc).isoformat()
    )