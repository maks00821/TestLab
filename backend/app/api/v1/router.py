from fastapi import APIRouter

from app.api.v1.endpoints import auth, bugs, dashboard, projects, test_cases, test_runs, users

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth.router)
api_router.include_router(projects.router)
api_router.include_router(test_cases.router)
api_router.include_router(test_runs.router)
api_router.include_router(bugs.router)
api_router.include_router(users.router)
api_router.include_router(dashboard.router)