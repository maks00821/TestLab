from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response
from sqlalchemy.orm import Session

from app.api.deps import CurrentUser, require_roles
from app.core.enums import TestRunResultStatus, TestRunStatus, UserRole
from app.db.session import get_db
from app.models.user import User
from app.schemas.test_run import (
    TestRunCreate,
    TestRunListResponse,
    TestRunRead,
    TestRunResultCreate,
    TestRunResultRead,
    TestRunResultUpdate,
    TestRunUpdate,
)
from app.services.test_run_result_service import TestRunResultService
from app.services.test_run_service import TestRunService

router = APIRouter(prefix="/test-runs", tags=["Test Runs"])

RunManagerUser = Annotated[
    User,
    Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER)),
]

ResultCreatorUser = Annotated[
    User,
    Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER, UserRole.QA)),
]

ResultDeleterUser = Annotated[
    User,
    Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER)),
]


# Test Runs Endpoints


@router.post("", status_code=201, response_model=TestRunRead)
def create_test_run(
    payload: TestRunCreate,
    user: RunManagerUser,
    db: Session = Depends(get_db),
):
    return TestRunService(db).create_test_run(payload, user)


@router.get("", response_model=TestRunListResponse)
def list_test_runs(
    user: CurrentUser,
    db: Session = Depends(get_db),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    project_id: int | None = Query(default=None, gt=0),
    status: TestRunStatus | None = Query(default=None),
    search: str | None = Query(default=None, max_length=200),
):
    return TestRunService(db).list_test_runs(
        page=page,
        page_size=page_size,
        project_id=project_id,
        status=status.value if status else None,
        search=search,
    )


@router.get("/{test_run_id}", response_model=TestRunRead)
def get_test_run(
    test_run_id: Annotated[int, Path(ge=1)],
    user: CurrentUser,
    db: Session = Depends(get_db),
):
    return TestRunService(db).get_test_run(test_run_id)


@router.patch("/{test_run_id}", response_model=TestRunRead)
def update_test_run(
    test_run_id: Annotated[int, Path(ge=1)],
    payload: TestRunUpdate,
    user: RunManagerUser,
    db: Session = Depends(get_db),
):
    return TestRunService(db).update_test_run(test_run_id, payload)


@router.delete("/{test_run_id}", status_code=204)
def delete_test_run(
    test_run_id: Annotated[int, Path(ge=1)],
    user: RunManagerUser,
    db: Session = Depends(get_db),
):
    TestRunService(db).delete_test_run(test_run_id)
    return Response(status_code=204)


# Test Run Results Endpoints


@router.post("/{test_run_id}/results", status_code=201, response_model=TestRunResultRead)
def create_result(
    test_run_id: Annotated[int, Path(ge=1)],
    payload: TestRunResultCreate,
    user: ResultCreatorUser,
    db: Session = Depends(get_db),
):
    return TestRunResultService(db).create_result(test_run_id, payload)


@router.get("/{test_run_id}/results", response_model=list[TestRunResultRead])
def list_results(
    test_run_id: Annotated[int, Path(ge=1)],
    user: CurrentUser,
    db: Session = Depends(get_db),
):
    return TestRunResultService(db).list_results(test_run_id)


@router.get("/{test_run_id}/results/{result_id}", response_model=TestRunResultRead)
def get_result(
    test_run_id: Annotated[int, Path(ge=1)],
    result_id: Annotated[int, Path(ge=1)],
    user: CurrentUser,
    db: Session = Depends(get_db),
):
    return TestRunResultService(db).get_result(test_run_id, result_id)


@router.patch("/{test_run_id}/results/{result_id}", response_model=TestRunResultRead)
def update_result(
    test_run_id: Annotated[int, Path(ge=1)],
    result_id: Annotated[int, Path(ge=1)],
    payload: TestRunResultUpdate,
    user: ResultCreatorUser,
    db: Session = Depends(get_db),
):
    return TestRunResultService(db).update_result(test_run_id, result_id, payload)


@router.delete("/{test_run_id}/results/{result_id}", status_code=204)
def delete_result(
    test_run_id: Annotated[int, Path(ge=1)],
    result_id: Annotated[int, Path(ge=1)],
    user: ResultDeleterUser,
    db: Session = Depends(get_db),
):
    TestRunResultService(db).delete_result(test_run_id, result_id)
    return Response(status_code=204)