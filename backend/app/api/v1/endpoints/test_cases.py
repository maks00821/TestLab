from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response
from sqlalchemy.orm import Session

from app.api.deps import CurrentUser, require_roles
from app.core.enums import TestCasePriority, TestCaseStatus, UserRole
from app.db.session import get_db
from app.models.user import User
from app.schemas.test_case import (
    TestCaseCreate,
    TestCaseListResponse,
    TestCaseRead,
    TestCaseUpdate,
)
from app.services.test_case_service import TestCaseService

router = APIRouter(prefix="/test-cases", tags=["Test Cases"])

CreateUpdateUser = Annotated[
    User,
    Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER, UserRole.QA)),
]

DeleteUser = Annotated[
    User,
    Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER)),
]


@router.post("", status_code=201, response_model=TestCaseRead)
def create_test_case(
    payload: TestCaseCreate,
    user: CreateUpdateUser,
    db: Session = Depends(get_db),
):
    return TestCaseService(db).create_test_case(payload, user)


@router.get("", response_model=TestCaseListResponse)
def list_test_cases(
    user: CurrentUser,
    db: Session = Depends(get_db),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    project_id: int | None = Query(default=None, gt=0),
    status: TestCaseStatus | None = Query(default=None),
    priority: TestCasePriority | None = Query(default=None),
    search: str | None = Query(default=None, max_length=200),
):
    return TestCaseService(db).list_test_cases(
        page=page,
        page_size=page_size,
        project_id=project_id,
        status=status.value if status else None,
        priority=priority.value if priority else None,
        search=search,
    )


@router.get("/{test_case_id}", response_model=TestCaseRead)
def get_test_case(
    test_case_id: Annotated[int, Path(ge=1)],
    user: CurrentUser,
    db: Session = Depends(get_db),
):
    return TestCaseService(db).get_test_case(test_case_id)


@router.patch("/{test_case_id}", response_model=TestCaseRead)
def update_test_case(
    test_case_id: Annotated[int, Path(ge=1)],
    payload: TestCaseUpdate,
    user: CreateUpdateUser,
    db: Session = Depends(get_db),
):
    return TestCaseService(db).update_test_case(test_case_id, payload)


@router.delete("/{test_case_id}", status_code=204)
def delete_test_case(
    test_case_id: Annotated[int, Path(ge=1)],
    user: DeleteUser,
    db: Session = Depends(get_db),
):
    TestCaseService(db).delete_test_case(test_case_id)
    return Response(status_code=204)