from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.enums import TestRunResultStatus
from app.core.errors import BadRequestError, ConflictError, NotFoundError
from app.models.test_run import TestRun
from app.models.test_run_result import TestRunResult
from app.repositories import (
    test_case_repository,
    test_run_repository,
    test_run_result_repository,
)
from app.schemas.test_run import TestRunResultCreate, TestRunResultUpdate


class TestRunResultService:
    def __init__(self, db: Session):
        self.db = db

    def _ensure_run_exists(self, test_run_id: int) -> TestRun:
        test_run = test_run_repository.get_by_id(self.db, test_run_id)

        if test_run is None:
            raise NotFoundError("Test run not found")

        return test_run

    def _ensure_case_in_project(self, test_run: TestRun, test_case_id: int) -> None:
        test_case = test_case_repository.get_by_id(self.db, test_case_id)

        if test_case is None:
            raise NotFoundError("Test case not found")

        if test_case.project_id != test_run.project_id:
            raise BadRequestError("Test case does not belong to the test run's project")

    def create_result(self, test_run_id: int, payload: TestRunResultCreate) -> TestRunResult:
        test_run = self._ensure_run_exists(test_run_id)
        self._ensure_case_in_project(test_run, payload.test_case_id)

        existing = test_run_result_repository.get_by_run_and_case(
            self.db, test_run_id, payload.test_case_id
        )

        if existing:
            raise ConflictError("Result for this test case already exists in this test run")

        result = TestRunResult(
            test_run_id=test_run_id,
            test_case_id=payload.test_case_id,
            status=payload.status.value,
            actual_result=payload.actual_result,
            comment=payload.comment,
        )

        try:
            return test_run_result_repository.create(self.db, result)
        except IntegrityError:
            self.db.rollback()
            raise ConflictError("Result for this test case already exists in this test run")

    def get_result(self, test_run_id: int, result_id: int) -> TestRunResult:
        self._ensure_run_exists(test_run_id)

        result = test_run_result_repository.get_by_id(self.db, result_id)

        if result is None or result.test_run_id != test_run_id:
            raise NotFoundError("Test run result not found")

        return result

    def list_results(self, test_run_id: int) -> list[TestRunResult]:
        self._ensure_run_exists(test_run_id)
        return test_run_result_repository.list_by_run(self.db, test_run_id)

    def update_result(
        self, test_run_id: int, result_id: int, payload: TestRunResultUpdate
    ) -> TestRunResult:
        result = self.get_result(test_run_id, result_id)
        data = payload.model_dump(exclude_unset=True)

        if "status" in data:
            data["status"] = data["status"].value

        now = datetime.now(timezone.utc)

        if "status" in data and data["status"] != TestRunResultStatus.NOT_RUN.value:
            if result.started_at is None:
                result.started_at = now

            if result.finished_at is None and data["status"] in {
                TestRunResultStatus.PASSED.value,
                TestRunResultStatus.FAILED.value,
                TestRunResultStatus.BLOCKED.value,
                TestRunResultStatus.SKIPPED.value,
            }:
                result.finished_at = now

        for field, value in data.items():
            setattr(result, field, value)

        return test_run_result_repository.save(self.db, result)

    def delete_result(self, test_run_id: int, result_id: int) -> None:
        result = self.get_result(test_run_id, result_id)
        test_run_result_repository.delete(self.db, result)