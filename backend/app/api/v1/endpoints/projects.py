from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response
from sqlalchemy.orm import Session

from app.api.deps import CurrentUser, require_roles
from app.core.enums import UserRole
from app.db.session import get_db
from app.models.user import User
from app.schemas.project import (
    ProjectCreate,
    ProjectListResponse,
    ProjectRead,
    ProjectUpdate,
)
from app.services.project_service import ProjectService

router = APIRouter(prefix="/projects", tags=["Projects"])

ProjectManagerUser = Annotated[
    User,
    Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER)),
]


@router.post("", status_code=201, response_model=ProjectRead)
def create_project(
    payload: ProjectCreate,
    user: ProjectManagerUser,
    db: Session = Depends(get_db),
):
    return ProjectService(db).create_project(payload, user)


@router.get("", response_model=ProjectListResponse)
def list_projects(
    user: CurrentUser,
    db: Session = Depends(get_db),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None, max_length=200),
):
    return ProjectService(db).list_projects(
        page=page,
        page_size=page_size,
        search=search,
    )


@router.get("/{project_id}", response_model=ProjectRead)
def get_project(
    project_id: Annotated[int, Path(ge=1)],
    user: CurrentUser,
    db: Session = Depends(get_db),
):
    return ProjectService(db).get_project(project_id)


@router.patch("/{project_id}", response_model=ProjectRead)
def update_project(
    project_id: Annotated[int, Path(ge=1)],
    payload: ProjectUpdate,
    user: ProjectManagerUser,
    db: Session = Depends(get_db),
):
    return ProjectService(db).update_project(project_id, payload)


@router.delete("/{project_id}", status_code=204)
def delete_project(
    project_id: Annotated[int, Path(ge=1)],
    user: ProjectManagerUser,
    db: Session = Depends(get_db),
):
    ProjectService(db).delete_project(project_id)
    return Response(status_code=204)