from sqlalchemy.orm import Session

from app.core.enums import BugStatus
from app.core.errors import BadRequestError, NotFoundError
from app.models.bug import Bug
from app.models.user import User
from app.repositories import (
    bug_repository,
    project_repository,
    test_case_repository,
    test_run_repository,
    user_repository,
)
from app.schemas.bug import (
    BugAssigneeUpdate,
    BugCreate,
    BugStatusUpdate,
    BugUpdate,
)

ALLOWED_TRANSITIONS = {
    BugStatus.OPEN: {BugStatus.IN_PROGRESS, BugStatus.RESOLVED},
    BugStatus.IN_PROGRESS: {BugStatus.RESOLVED, BugStatus.OPEN},
    BugStatus.RESOLVED: {BugStatus.CLOSED, BugStatus.REOPENED},
    BugStatus.CLOSED: {BugStatus.REOPENED},
    BugStatus.REOPENED: {BugStatus.IN_PROGRESS, BugStatus.RESOLVED},
}


class BugService:
    def __init__(self, db: Session):
        self.db = db

    def _validate_relationships(
        self, project_id: int, test_case_id: int | None, test_run_id: int | None
    ):
        project = project_repository.get_by_id(self.db, project_id)
        if not project:
            raise NotFoundError("Project not found")

        if test_case_id is not None:
            tc = test_case_repository.get_by_id(self.db, test_case_id)
            if not tc:
                raise NotFoundError("Test case not found")
            if tc.project_id != project_id:
                raise BadRequestError("Test case does not belong to the specified project")

        if test_run_id is not None:
            tr = test_run_repository.get_by_id(self.db, test_run_id)
            if not tr:
                raise NotFoundError("Test run not found")
            if tr.project_id != project_id:
                raise BadRequestError("Test run does not belong to the specified project")

    def _validate_assignee(self, assignee_id: int | None):
        if assignee_id is not None:
            user = user_repository.get_by_id(self.db, assignee_id)
            if not user:
                raise NotFoundError("Assignee not found")
            if not user.is_active:
                raise BadRequestError("Assignee must be an active user")

    def create_bug(self, payload: BugCreate, current_user: User) -> Bug:
        self._validate_relationships(
            payload.project_id, payload.test_case_id, payload.test_run_id
        )
        self._validate_assignee(payload.assignee_id)

        bug = Bug(
            title=payload.title,
            description=payload.description,
            project_id=payload.project_id,
            test_case_id=payload.test_case_id,
            test_run_id=payload.test_run_id,
            reporter_id=current_user.id,
            assignee_id=payload.assignee_id,
            priority=payload.priority.value,
            severity=payload.severity.value,
            status=BugStatus.OPEN.value,
        )
        return bug_repository.create(self.db, bug)

    def get_bug(self, bug_id: int) -> Bug:
        bug = bug_repository.get_by_id(self.db, bug_id)
        if not bug:
            raise NotFoundError("Bug not found")
        return bug

    def list_bugs(self, **kwargs) -> dict:
        items, total, pages = bug_repository.list_bugs(self.db, **kwargs)
        return {
            "items": items,
            "total": total,
            "page": kwargs["page"],
            "page_size": kwargs["page_size"],
            "pages": pages,
        }

    def update_bug(self, bug_id: int, payload: BugUpdate) -> Bug:
        bug = self.get_bug(bug_id)
        data = payload.model_dump(exclude_unset=True)

        if "assignee_id" in data:
            self._validate_assignee(data["assignee_id"])

        for field, value in data.items():
            if hasattr(value, "value"):
                value = value.value
            setattr(bug, field, value)

        return bug_repository.save(self.db, bug)

    def delete_bug(self, bug_id: int) -> None:
        bug = self.get_bug(bug_id)
        bug_repository.delete(self.db, bug)

    def change_status(self, bug_id: int, payload: BugStatusUpdate) -> Bug:
        bug = self.get_bug(bug_id)
        current_status = BugStatus(bug.status)
        new_status = payload.status

        allowed = ALLOWED_TRANSITIONS.get(current_status, set())
        if new_status not in allowed:
            raise BadRequestError(
                f"Invalid status transition from {current_status.value} to {new_status.value}"
            )

        bug.status = new_status.value
        return bug_repository.save(self.db, bug)

    def assign_bug(self, bug_id: int, payload: BugAssigneeUpdate) -> Bug:
        bug = self.get_bug(bug_id)
        self._validate_assignee(payload.assignee_id)
        bug.assignee_id = payload.assignee_id
        return bug_repository.save(self.db, bug)