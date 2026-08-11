from enum import Enum


class UserRole(str, Enum):
    ADMIN = "ADMIN"
    MANAGER = "MANAGER"
    QA = "QA"
    DEVELOPER = "DEVELOPER"
    VIEWER = "VIEWER"