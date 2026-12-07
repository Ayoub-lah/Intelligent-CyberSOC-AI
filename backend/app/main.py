from fastapi import FastAPI

from backend.app.core.config import settings
from backend.app.api.v1.router import api_router


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    description="""
    Intelligent Security Operations Center Assistant.

    Powered by:
    - Small Language Models
    - Hybrid RAG
    - Knowledge Graphs
    - Agentic AI
    - LLM Security
    - LLMOps
    """
)


# Register API routes
app.include_router(
    api_router,
    prefix=settings.API_PREFIX
)


@app.get("/", tags=["System"])
def root():

    return {
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "documentation": "/docs",
        "health": f"{settings.API_PREFIX}/health"
    }