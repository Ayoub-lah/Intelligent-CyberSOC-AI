"""Record input revisions consistently across the experimental commands."""
import hashlib
import platform
from datetime import datetime, timezone

from backend.app.core.config import BASE_DIR


def provenance(*files: str) -> dict:
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "sha256": {
            name: hashlib.sha256((BASE_DIR / name).read_bytes()).hexdigest()
            for name in files
        },
    }
