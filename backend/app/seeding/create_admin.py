from app.core.enums import UserRole
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.user import User
from app.repositories import user_repository


def create_admin(
    email: str = "admin@testlab.com",
    password: str = "Admin123!",
    name: str = "Admin",
) -> None:
    db = SessionLocal()

    try:
        existing = user_repository.get_by_email(db, email)

        if existing:
            print(f"User {email} already exists")
            return

        user = User(
            email=email.strip().lower(),
            name=name,
            hashed_password=hash_password(password),
            role=UserRole.ADMIN.value,
            is_active=True,
        )

        db.add(user)
        db.commit()

        print(f"Admin user {email} created")

    finally:
        db.close()


if __name__ == "__main__":
    create_admin()