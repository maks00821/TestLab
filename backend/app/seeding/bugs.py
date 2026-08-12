from sqlalchemy import select

from app.db.session import SessionLocal
from app.models.bug import Bug
from app.models.project import Project
from app.models.test_case import TestCase
from app.models.test_run import TestRun
from app.models.user import User


def create_bugs() -> None:
    db = SessionLocal()

    try:
        admin = db.scalar(select(User).where(User.email == "admin@testlab.com"))
        qa = db.scalar(select(User).where(User.email == "qa@testlab.com"))
        project = db.scalar(select(Project))
        tc = db.scalar(select(TestCase))
        tr = db.scalar(select(TestRun))

        if not all([admin, qa, project]):
            print("Missing base data for bugs seed.")
            return

        bugs_data = [
            {
                "title": "Login button missing",
                "priority": "HIGH",
                "severity": "MAJOR",
                "status": "OPEN",
                "reporter": qa,
                "assignee": admin,
                "tc": tc,
                "tr": tr,
            },
            {
                "title": "Typo in footer",
                "priority": "LOW",
                "severity": "TRIVIAL",
                "status": "RESOLVED",
                "reporter": admin,
                "assignee": qa,
                "tc": None,
                "tr": None,
            },
            {
                "title": "App crashes on checkout",
                "priority": "CRITICAL",
                "severity": "CRITICAL",
                "status": "IN_PROGRESS",
                "reporter": qa,
                "assignee": admin,
                "tc": tc,
                "tr": None,
            },
        ]

        created = 0
        for b in bugs_data:
            exists = db.scalar(select(Bug).where(Bug.title == b["title"]))
            if not exists:
                bug = Bug(
                    title=b["title"],
                    project_id=project.id,
                    test_case_id=b["tc"].id if b["tc"] else None,
                    test_run_id=b["tr"].id if b["tr"] else None,
                    reporter_id=b["reporter"].id,
                    assignee_id=b["assignee"].id if b["assignee"] else None,
                    priority=b["priority"],
                    severity=b["severity"],
                    status=b["status"],
                )
                db.add(bug)
                created += 1

        db.commit()
        print(f"Bugs seed completed. Created: {created}")

    finally:
        db.close()


if __name__ == "__main__":
    create_bugs()