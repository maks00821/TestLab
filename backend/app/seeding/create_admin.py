from app.core.enums import UserRole
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.user import User
from app.repositories import user_repository


USERS = [
    {
        "email": "admin@testlab.com",
        "password": "Admin123!",
        "name": "Admin",
        "role": UserRole.ADMIN.value,
    },
    {
        "email": "manager@testlab.com",
        "password": "Manager123!",
        "name": "Manager",
        "role": UserRole.MANAGER.value,
    },
    {
        "email": "qa@testlab.com",
        "password": "Qa123!",
        "name": "QA",
        "role": UserRole.QA.value,
    },
    {
        "email": "viewer@testlab.com",
        "password": "Viewer123!",
        "name": "Viewer",
        "role": UserRole.VIEWER.value,
    },
]


def create_users() -> None:
    db = SessionLocal()

    try:
        for user_data in USERS:
            email = user_data["email"]

            existing = user_repository.get_by_email(db, email)

            if existing:
                print(f"User {email} already exists")
                continue

            user = User(
                email=email.strip().lower(),
                name=user_data["name"],
                hashed_password=hash_password(user_data["password"]),
                role=user_data["role"],
                is_active=True,
            )

            db.add(user)
            db.commit()

            print(
                f"{user_data['role']} user {email} created"
            )

    finally:
        db.close()


if __name__ == "__main__":
    create_users()