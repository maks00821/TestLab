from sqlalchemy import select

from app.db.session import SessionLocal
from app.models.project import Project
from app.models.test_case import TestCase
from app.models.test_run import TestRun
from app.models.test_run_result import TestRunResult
from app.models.user import User


def get_admin_user(db):
    return db.scalar(select(User).where(User.email == "admin@testlab.com"))


def get_first_project(db):
    return db.scalar(select(Project))


def create_test_runs() -> None:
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

        test_cases = db.scalars(
            select(TestCase).where(TestCase.project_id == project.id).limit(3)
        ).all()

        if not test_cases:
            print("No test cases found. Run test_cases seed first.")
            return

        existing_run = db.scalar(
            select(TestRun).where(TestRun.name == "Initial Test Run")
        )

        if existing_run:
            print("Test run already exists. Skipping.")
            return

        test_run = TestRun(
            project_id=project.id,
            name="Initial Test Run",
            description="First automated test run",
            status="CREATED",
            created_by=admin.id,
        )

        db.add(test_run)
        db.commit()
        db.refresh(test_run)

        for i, tc in enumerate(test_cases):
            result = TestRunResult(
                test_run_id=test_run.id,
                test_case_id=tc.id,
                status="PASSED" if i == 0 else "NOT_RUN",
            )
            db.add(result)

        db.commit()

        print(f"Test runs seed completed. Created: 1 TestRun, {len(test_cases)} Results")

    finally:
        db.close()


if __name__ == "__main__":
    create_test_runs()