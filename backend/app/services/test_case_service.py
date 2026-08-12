from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.models.test_case import TestCase
from app.models.user import User
from app.repositories import project_repository, test_case_repository
from app.schemas.test_case import TestCaseCreate, TestCaseUpdate


class TestCaseService:
    def __init__(self, db: Session):
        self.db = db

    def _ensure_project_exists(self, project_id: int) -> None:
        if project_repository.get_by_id(self.db, project_id) is None:
            raise NotFoundError("Project not found")

    def create_test_case(self, payload: TestCaseCreate, current_user: User) -> TestCase:
        self._ensure_project_exists(payload.project_id)

        test_case = TestCase(
            project_id=payload.project_id,
            title=payload.title,
            description=payload.description,
            priority=payload.priority.value,
            status=payload.status.value,
            preconditions=payload.preconditions,
            expected_result=payload.expected_result,
            author_id=current_user.id,
        )

        return test_case_repository.create(self.db, test_case)

    def get_test_case(self, test_case_id: int) -> TestCase:
        test_case = test_case_repository.get_by_id(self.db, test_case_id)

        if test_case is None:
            raise NotFoundError("Test case not found")

        return test_case

    def list_test_cases(self, **kwargs) -> dict:
        items, total, pages = test_case_repository.list_test_cases(self.db, **kwargs)

        return {
            "items": items,
            "total": total,
            "page": kwargs["page"],
            "page_size": kwargs["page_size"],
            "pages": pages,
        }

    def update_test_case(self, test_case_id: int, payload: TestCaseUpdate) -> TestCase:
        test_case = self.get_test_case(test_case_id)

        data = payload.model_dump(exclude_unset=True)

        for field, value in data.items():
            if hasattr(value, "value"):  # Enum to string
                value = value.value
            setattr(test_case, field, value)

        return test_case_repository.save(self.db, test_case)

    def delete_test_case(self, test_case_id: int) -> None:
        test_case = self.get_test_case(test_case_id)
        test_case_repository.delete(self.db, test_case)