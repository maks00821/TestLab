from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import ExpiredSignatureError, InvalidTokenError
from sqlalchemy.orm import Session

from app.core.enums import UserRole
from app.core.errors import ForbiddenError, UnauthorizedError
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.user import User
from app.repositories import user_repository

http_bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(http_bearer)],
    db: Session = Depends(get_db),
) -> User:
    if (
        credentials is None
        or credentials.scheme.lower() != "bearer"
        or not credentials.credentials
    ):
        raise UnauthorizedError("Not authenticated")

    token = credentials.credentials

    try:
        payload = decode_access_token(token)
    except ExpiredSignatureError:
        raise UnauthorizedError("Token has expired")
    except InvalidTokenError:
        raise UnauthorizedError("Invalid token")

    subject = payload.get("sub")

    if subject is None:
        raise UnauthorizedError("Invalid token")

    try:
        user_id = int(subject)
    except ValueError:
        raise UnauthorizedError("Invalid token")

    user = user_repository.get_by_id(db, user_id)

    if user is None:
        raise UnauthorizedError("Invalid token")

    if not user.is_active:
        raise ForbiddenError("User account is inactive")

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_roles(*roles: UserRole):
    def role_checker(user: CurrentUser) -> User:
        allowed_roles = {role.value for role in roles}

        if user.role not in allowed_roles:
            raise ForbiddenError(
                "You do not have permission to perform this action"
            )

        return user

    return role_checker