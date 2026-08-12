from sqlalchemy import select

from app.db.session import SessionLocal
from app.models.project import Project
from app.models.test_case import TestCase
from app.models.user import User


def get_admin_user(db):
    return db.scalar(select(User).where(User.email == "admin@testlab.com"))


def get_first_project(db):
    return db.scalar(select(Project))


def create_test_cases() -> None:
    db = SessionLocal()

    try:
        admin = get_admin_user(db)

        if not admin:
            print("Admin not found. Run create_admin first.")
            return

        project = get_first_project(db)

        if not project:
            print("No projects found. Run create_projects first.")
            return

        test_cases_data = [
            {
                "title": "Verify login with valid credentials",
                "description": "Check that user can login",
                "priority": "HIGH",
                "status": "ACTIVE",
                "preconditions": "User is registered",
                "expected_result": "User is redirected to dashboard",
            },
            {
                "title": "Verify login with invalid password",
                "description": "Check error message",
                "priority": "MEDIUM",
                "status": "DRAFT",
                "preconditions": "User is registered",
                "expected_result": "Error message is displayed",
            },
            {
                "title": "Check project creation form validation",
                "description": "Empty fields validation",
                "priority": "LOW",
                "status": "ACTIVE",
                "preconditions": "User has MANAGER role",
                "expected_result": "Validation errors are shown",
            },
        ]

        created = 0

        for tc_data in test_cases_data:
            existing = db.scalar(
                select(TestCase).where(TestCase.title == tc_data["title"])
            )

            if not existing:
                tc = TestCase(
                    project_id=project.id,
                    title=tc_data["title"],
                    description=tc_data["description"],
                    priority=tc_data["priority"],
                    status=tc_data["status"],
                    preconditions=tc_data["preconditions"],
                    expected_result=tc_data["expected_result"],
                    author_id=admin.id,
                )
                db.add(tc)
                created += 1

        db.commit()

        print(f"Test cases seed completed. Created: {created}")

    finally:
        db.close()


if __name__ == "__main__":
    create_test_cases()