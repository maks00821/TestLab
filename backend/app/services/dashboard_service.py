from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.repositories import dashboard_repository
from app.schemas.dashboard import (
    BugStatistics,
    DashboardResponse,
    TestCaseStatistics,
    TestRunResultStatistics,
    TestRunStatistics,
)


class DashboardService:
    def __init__(self, db: Session):
        self.db = db

    def get_dashboard(self, project_id: int | None = None) -> DashboardResponse:
        """Get dashboard statistics, optionally filtered by project."""

        # Check project exists if specified
        if project_id is not None:
            if not dashboard_repository.check_project_exists(self.db, project_id):
                raise NotFoundError("Project not found")

        # Get all statistics
        overall = dashboard_repository.get_overall_statistics(self.db, project_id)
        test_cases = dashboard_repository.get_test_case_statistics(self.db, project_id)
        test_runs = dashboard_repository.get_test_run_statistics(self.db, project_id)
        test_run_results = dashboard_repository.get_test_run_result_statistics(
            self.db, project_id
        )
        bugs = dashboard_repository.get_bug_statistics(self.db, project_id)

        # Build response
        return DashboardResponse(
            total_projects=overall["total_projects"],
            active_projects=overall["active_projects"],
            total_test_cases=overall["total_test_cases"],
            total_test_runs=overall["total_test_runs"],
            total_bugs=overall["total_bugs"],
            test_cases=TestCaseStatistics(**test_cases),
            test_runs=TestRunStatistics(**test_runs),
            test_run_results=TestRunResultStatistics(**test_run_results),
            bugs=BugStatistics(**bugs),
        )