from fastapi import APIRouter

from app.api.v1.routes import analytics

# APIRouter is provided by FastAPI. It allows us to group related API endpoints together instead of defining every endpoint directly inside main.py.
api_router = APIRouter()

api_router.include_router(
    analytics.router,
    tags=["Query"]
)
