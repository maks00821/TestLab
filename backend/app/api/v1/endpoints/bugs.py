from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response
from sqlalchemy.orm import Session

from app.api.deps import CurrentUser, require_roles
from app.core.enums import BugPriority, BugSeverity, BugStatus, UserRole
from app.db.session import get_db
from app.models.user import User
from app.schemas.bug import (
    BugAssigneeUpdate,
    BugCreate,
    BugListResponse,
    BugRead,
    BugStatusUpdate,
    BugUpdate,
)
from app.services.bug_service import BugService

router = APIRouter(prefix="/bugs", tags=["Bugs"])

BugCreatorUpdater = Annotated[
    User, Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER, UserRole.QA))
]
BugDeleter = Annotated[
    User, Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER))
]


@router.post("", status_code=201, response_model=BugRead)
def create_bug(
    payload: BugCreate, user: BugCreatorUpdater, db: Session = Depends(get_db)
):
    return BugService(db).create_bug(payload, user)


@router.get("", response_model=BugListResponse)
def list_bugs(
    user: CurrentUser,
    db: Session = Depends(get_db),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    project_id: int | None = Query(default=None, gt=0),
    test_case_id: int | None = Query(default=None, gt=0),
    test_run_id: int | None = Query(default=None, gt=0),
    reporter_id: int | None = Query(default=None, gt=0),
    assignee_id: int | None = Query(default=None, gt=0),
    status: BugStatus | None = Query(default=None),
    priority: BugPriority | None = Query(default=None),
    severity: BugSeverity | None = Query(default=None),
    search: str | None = Query(default=None, max_length=200),
):
    return BugService(db).list_bugs(
        page=page,
        page_size=page_size,
        project_id=project_id,
        test_case_id=test_case_id,
        test_run_id=test_run_id,
        reporter_id=reporter_id,
        assignee_id=assignee_id,
        status=status.value if status else None,
        priority=priority.value if priority else None,
        severity=severity.value if severity else None,
        search=search,
    )


@router.get("/{bug_id}", response_model=BugRead)
def get_bug(
    bug_id: Annotated[int, Path(ge=1)], user: CurrentUser, db: Session = Depends(get_db)
):
    return BugService(db).get_bug(bug_id)


@router.patch("/{bug_id}", response_model=BugRead)
def update_bug(
    bug_id: Annotated[int, Path(ge=1)],
    payload: BugUpdate,
    user: BugCreatorUpdater,
    db: Session = Depends(get_db),
):
    return BugService(db).update_bug(bug_id, payload)


@router.delete("/{bug_id}", status_code=204)
def delete_bug(
    bug_id: Annotated[int, Path(ge=1)], user: BugDeleter, db: Session = Depends(get_db)
):
    BugService(db).delete_bug(bug_id)
    return Response(status_code=204)


@router.patch("/{bug_id}/status", response_model=BugRead)
def change_status(
    bug_id: Annotated[int, Path(ge=1)],
    payload: BugStatusUpdate,
    user: BugCreatorUpdater,
    db: Session = Depends(get_db),
):
    return BugService(db).change_status(bug_id, payload)


@router.patch("/{bug_id}/assignee", response_model=BugRead)
def assign_bug(
    bug_id: Annotated[int, Path(ge=1)],
    payload: BugAssigneeUpdate,
    user: BugCreatorUpdater,
    db: Session = Depends(get_db),
):
    return BugService(db).assign_bug(bug_id, payload)