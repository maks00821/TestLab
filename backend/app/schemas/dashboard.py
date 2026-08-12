from pydantic import BaseModel


class TestCaseStatistics(BaseModel):
    total: int
    draft: int
    active: int
    deprecated: int


class TestRunStatistics(BaseModel):
    total: int
    created: int
    running: int
    completed: int
    failed: int
    cancelled: int


class TestRunResultStatistics(BaseModel):
    total: int
    passed: int
    failed: int
    blocked: int
    skipped: int
    not_run: int


class BugStatusStatistics(BaseModel):
    open: int
    in_progress: int
    resolved: int
    closed: int
    reopened: int


class BugSeverityStatistics(BaseModel):
    trivial: int
    minor: int
    major: int
    critical: int


class BugPriorityStatistics(BaseModel):
    low: int
    medium: int
    high: int
    critical: int


class BugStatistics(BaseModel):
    total: int
    by_status: BugStatusStatistics
    by_severity: BugSeverityStatistics
    by_priority: BugPriorityStatistics


class DashboardResponse(BaseModel):
    total_projects: int
    active_projects: int
    total_test_cases: int
    total_test_runs: int
    total_bugs: int
    test_cases: TestCaseStatistics
    test_runs: TestRunStatistics
    test_run_results: TestRunResultStatistics
    bugs: BugStatistics