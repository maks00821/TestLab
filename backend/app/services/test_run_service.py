from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.enums import TestRunStatus
from app.core.errors import BadRequestError, NotFoundError
from app.models.test_run import TestRun
from app.models.user import User
from app.repositories import project_repository, test_run_repository
from app.schemas.test_run import TestRunCreate, TestRunUpdate

ALLOWED_TRANSITIONS = {
    TestRunStatus.CREATED: {TestRunStatus.RUNNING, TestRunStatus.CANCELLED},
    TestRunStatus.RUNNING: {
        TestRunStatus.COMPLETED,
        TestRunStatus.FAILED,
        TestRunStatus.CANCELLED,
    },
}


class TestRunService:
    def __init__(self, db: Session):
        self.db = db

    def _ensure_project_exists(self, project_id: int) -> None:
        if project_repository.get_by_id(self.db, project_id) is None:
            raise NotFoundError("Project not found")

    def create_test_run(self, payload: TestRunCreate, current_user: User) -> TestRun:
        self._ensure_project_exists(payload.project_id)

        test_run = TestRun(
            project_id=payload.project_id,
            name=payload.name,
            description=payload.description,
            status=TestRunStatus.CREATED.value,
            created_by=current_user.id,
        )

        return test_run_repository.create(self.db, test_run)

    def get_test_run(self, test_run_id: int) -> TestRun:
        test_run = test_run_repository.get_by_id(self.db, test_run_id)

        if test_run is None:
            raise NotFoundError("Test run not found")

        return test_run

    def list_test_runs(self, **kwargs) -> dict:
        items, total, pages = test_run_repository.list_test_runs(self.db, **kwargs)

        return {
            "items": items,
            "total": total,
            "page": kwargs["page"],
            "page_size": kwargs["page_size"],
            "pages": pages,
        }

    def update_test_run(self, test_run_id: int, payload: TestRunUpdate) -> TestRun:
        test_run = self.get_test_run(test_run_id)
        data = payload.model_dump(exclude_unset=True)

        if "status" in data:
            new_status = data["status"]
            current_status = TestRunStatus(test_run.status)
            allowed = ALLOWED_TRANSITIONS.get(current_status, set())

            if new_status not in allowed:
                raise BadRequestError(
                    f"Invalid status transition from {current_status.value} to {new_status.value}"
                )

            data["status"] = new_status.value

            now = datetime.now(timezone.utc)

            if new_status == TestRunStatus.RUNNING and test_run.started_at is None:
                test_run.started_at = now

            if new_status in {
                TestRunStatus.COMPLETED,
                TestRunStatus.FAILED,
                TestRunStatus.CANCELLED,
            }:
                if test_run.finished_at is None:
                    test_run.finished_at = now

        for field, value in data.items():
            setattr(test_run, field, value)

        return test_run_repository.save(self.db, test_run)

    def delete_test_run(self, test_run_id: int) -> None:
        test_run = self.get_test_run(test_run_id)
        test_run_repository.delete(self.db, test_run)