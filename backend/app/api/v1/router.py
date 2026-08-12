from fastapi import APIRouter

from app.api.v1.endpoints import auth, projects, test_cases

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth.router)
api_router.include_router(projects.router)
api_router.include_router(test_cases.router)