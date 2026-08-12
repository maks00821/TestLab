from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import CurrentUser
from app.db.session import get_db
from app.schemas.dashboard import DashboardResponse
from app.services.dashboard_service import DashboardService

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("", response_model=DashboardResponse)
def get_dashboard(
    user: CurrentUser,
    db: Session = Depends(get_db),
    project_id: int | None = Query(default=None, gt=0),
):
    """Get dashboard statistics.

    Returns aggregated statistics for projects, test cases, test runs, and bugs.
    Optionally filter by project_id.
    """
    return DashboardService(db).get_dashboard(project_id)