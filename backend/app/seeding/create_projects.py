from sqlalchemy import select

from app.db.session import SessionLocal
from app.models.project import Project
from app.models.user import User

PROJECTS = [
    {
        "name": "TestLab Demo",
        "key": "TLD",
        "description": "Demo project for QA automation",
    },
    {
        "name": "Shop API",
        "key": "SHOP",
        "description": "Demo shop API project",
    },
    {
        "name": "Mobile App",
        "key": "MOB",
        "description": "Demo mobile application project",
    },
]


def get_admin_user(db):
    return db.scalar(select(User).where(User.email == "admin@testlab.com"))


def create_projects() -> None:
    db = SessionLocal()

    try:
        admin = get_admin_user(db)

        if admin is None:
            print("Admin user not found. Run create_admin first.")
            return

        created_count = 0

        for project_data in PROJECTS:
            existing_project = db.scalar(
                select(Project).where(Project.key == project_data["key"])
            )

            if existing_project:
                continue

            project = Project(
                name=project_data["name"],
                key=project_data["key"],
                description=project_data["description"],
                owner_id=admin.id,
                is_active=True,
            )

            db.add(project)
            created_count += 1

        db.commit()

        print(f"Projects seed completed. Created: {created_count}")

    finally:
        db.close()


if __name__ == "__main__":
    create_projects()