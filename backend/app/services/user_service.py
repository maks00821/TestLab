from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import BadRequestError, ConflictError, NotFoundError
from app.core.security import hash_password
from app.models.user import User
from app.repositories import user_repository
from app.schemas.user import UserCreate, UserUpdate


class UserService:
    def __init__(self, db: Session):
        self.db = db

    def _check_email_unique(self, email: str, exclude_user_id: int | None = None) -> None:
        existing = user_repository.get_by_email(self.db, email)
        if existing and (exclude_user_id is None or existing.id != exclude_user_id):
            raise ConflictError("User with this email already exists")

    def list_users(
        self,
        *,
        page: int,
        page_size: int,
        search: str | None = None,
        role: str | None = None,
        is_active: bool | None = None,
    ) -> dict:
        items, total, pages = user_repository.list_users(
            self.db,
            page=page,
            page_size=page_size,
            search=search,
            role=role,
            is_active=is_active,
        )

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": pages,
        }

    def get_user(self, user_id: int) -> User:
        user = user_repository.get_by_id(self.db, user_id)
        if user is None:
            raise NotFoundError("User not found")
        return user

    def create_user(self, payload: UserCreate) -> User:
        self._check_email_unique(payload.email)

        user = User(
            email=payload.email,
            name=payload.name,
            hashed_password=hash_password(payload.password),
            role=payload.role.value,
            is_active=payload.is_active,
        )

        try:
            return user_repository.create(self.db, user)
        except IntegrityError:
            self.db.rollback()
            raise ConflictError("User with this email already exists")

    def update_user(
        self, user_id: int, payload: UserUpdate, current_user: User
    ) -> User:
        user = self.get_user(user_id)
        data = payload.model_dump(exclude_unset=True)

        # Self-protection: cannot deactivate yourself
        if "is_active" in data and data["is_active"] is False:
            if current_user.id == user_id:
                raise BadRequestError("You cannot deactivate your own account")

        if "name" in data and data["name"] is not None:
            user.name = data["name"]

        if "role" in data and data["role"] is not None:
            # Self-protection: cannot change your own role
            if current_user.id == user_id:
                raise BadRequestError("You cannot change your own role")
            user.role = data["role"].value

        if "is_active" in data and data["is_active"] is not None:
            user.is_active = data["is_active"]

        if "password" in data and data["password"] is not None:
            user.hashed_password = hash_password(data["password"])

        return user_repository.save(self.db, user)

    def delete_user(self, user_id: int, current_user: User) -> None:
        # Self-protection
        if current_user.id == user_id:
            raise BadRequestError("You cannot delete your own account")

        user = self.get_user(user_id)

        try:
            user_repository.delete(self.db, user)
        except IntegrityError:
            self.db.rollback()
            raise BadRequestError(
                "Cannot delete user: this user is referenced by projects, test cases, "
                "test runs, or bugs. Deactivate the user instead."
            )