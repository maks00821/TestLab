from sqlalchemy.orm import Session

from app.core.errors import ForbiddenError, UnauthorizedError
from app.core.security import create_access_token, verify_password
from app.models.user import User
from app.repositories import user_repository


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def login(self, email: str, password: str) -> tuple[str, User]:
        user = user_repository.get_by_email(self.db, email)

        if user is None or not verify_password(password, user.hashed_password):
            raise UnauthorizedError("Invalid email or password")

        if not user.is_active:
            raise ForbiddenError("User account is inactive")

        token = create_access_token(
            subject=str(user.id),
            role=user.role,
        )

        return token, user