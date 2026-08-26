from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.api.deps import CurrentUser, require_roles
from app.core.enums import UserRole
from app.db.session import get_db
from app.models.user import User
from app.schemas.user import (
    UserCreate,
    UserListResponse,
    UserRead,
    UserUpdate,
)
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["Users"])

AdminUser = Annotated[
    User,
    Depends(require_roles(UserRole.ADMIN)),
]


@router.get("", response_model=UserListResponse)
def list_users(
    user: CurrentUser,
    db: Session = Depends(get_db),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None, max_length=200),
    role: UserRole | None = Query(default=None),
    is_active: bool | None = Query(default=None),
):
    return UserService(db).list_users(
        page=page,
        page_size=page_size,
        search=search,
        role=role.value if role else None,
        is_active=is_active,
    )


@router.get("/{user_id}", response_model=UserRead)
def get_user(
    user_id: Annotated[int, Path(ge=1)],
    user: CurrentUser,
    db: Session = Depends(get_db),
):
    return UserService(db).get_user(user_id)


@router.post("", status_code=201, response_model=UserRead)
def create_user(
    payload: UserCreate,
    user: AdminUser,
    db: Session = Depends(get_db),
):
    return UserService(db).create_user(payload)


@router.patch("/{user_id}", response_model=UserRead)
def update_user(
    user_id: Annotated[int, Path(ge=1)],
    payload: UserUpdate,
    current_user: AdminUser,
    db: Session = Depends(get_db),
):
    return UserService(db).update_user(user_id, payload, current_user)


@router.delete("/{user_id}", status_code=204)
def delete_user(
    user_id: Annotated[int, Path(ge=1)],
    current_user: AdminUser,
    db: Session = Depends(get_db),
):
    UserService(db).delete_user(user_id, current_user)