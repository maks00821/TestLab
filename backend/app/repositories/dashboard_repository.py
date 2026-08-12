from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.models.bug import Bug
from app.models.project import Project
from app.models.test_case import TestCase
from app.models.test_run import TestRun
from app.models.test_run_result import TestRunResult


def get_overall_statistics(db: Session, project_id: int | None = None) -> dict:
    """Get overall counts for projects, test cases, test runs, and bugs."""

    # Projects
    projects_query = select(
        func.count(Project.id).label("total_projects"),
        func.count(case((Project.is_active == True, 1))).label("active_projects"),
    )
    projects_result = db.execute(projects_query).one()

    # Test Cases
    tc_query = select(func.count(TestCase.id))
    if project_id is not None:
        tc_query = tc_query.where(TestCase.project_id == project_id)
    total_test_cases = db.scalar(tc_query) or 0

    # Test Runs
    tr_query = select(func.count(TestRun.id))
    if project_id is not None:
        tr_query = tr_query.where(TestRun.project_id == project_id)
    total_test_runs = db.scalar(tr_query) or 0

    # Bugs
    bug_query = select(func.count(Bug.id))
    if project_id is not None:
        bug_query = bug_query.where(Bug.project_id == project_id)
    total_bugs = db.scalar(bug_query) or 0

    return {
        "total_projects": projects_result.total_projects or 0,
        "active_projects": projects_result.active_projects or 0,
        "total_test_cases": total_test_cases,
        "total_test_runs": total_test_runs,
        "total_bugs": total_bugs,
    }


def get_test_case_statistics(db: Session, project_id: int | None = None) -> dict:
    """Get test case counts by status."""
    query = select(
        func.count(TestCase.id).label("total"),
        func.count(case((TestCase.status == "DRAFT", 1))).label("draft"),
        func.count(case((TestCase.status == "ACTIVE", 1))).label("active"),
        func.count(case((TestCase.status == "DEPRECATED", 1))).label("deprecated"),
    )

    if project_id is not None:
        query = query.where(TestCase.project_id == project_id)

    result = db.execute(query).one()

    return {
        "total": result.total or 0,
        "draft": result.draft or 0,
        "active": result.active or 0,
        "deprecated": result.deprecated or 0,
    }


def get_test_run_statistics(db: Session, project_id: int | None = None) -> dict:
    """Get test run counts by status."""
    query = select(
        func.count(TestRun.id).label("total"),
        func.count(case((TestRun.status == "CREATED", 1))).label("created"),
        func.count(case((TestRun.status == "RUNNING", 1))).label("running"),
        func.count(case((TestRun.status == "COMPLETED", 1))).label("completed"),
        func.count(case((TestRun.status == "FAILED", 1))).label("failed"),
        func.count(case((TestRun.status == "CANCELLED", 1))).label("cancelled"),
    )

    if project_id is not None:
        query = query.where(TestRun.project_id == project_id)

    result = db.execute(query).one()

    return {
        "total": result.total or 0,
        "created": result.created or 0,
        "running": result.running or 0,
        "completed": result.completed or 0,
        "failed": result.failed or 0,
        "cancelled": result.cancelled or 0,
    }


def get_test_run_result_statistics(db: Session, project_id: int | None = None) -> dict:
    """Get test run result counts by status."""
    query = select(
        func.count(TestRunResult.id).label("total"),
        func.count(case((TestRunResult.status == "PASSED", 1))).label("passed"),
        func.count(case((TestRunResult.status == "FAILED", 1))).label("failed"),
        func.count(case((TestRunResult.status == "BLOCKED", 1))).label("blocked"),
        func.count(case((TestRunResult.status == "SKIPPED", 1))).label("skipped"),
        func.count(case((TestRunResult.status == "NOT_RUN", 1))).label("not_run"),
    )

    if project_id is not None:
        # Join with test_runs to filter by project
        query = query.join(TestRun, TestRunResult.test_run_id == TestRun.id).where(
            TestRun.project_id == project_id
        )

    result = db.execute(query).one()

    return {
        "total": result.total or 0,
        "passed": result.passed or 0,
        "failed": result.failed or 0,
        "blocked": result.blocked or 0,
        "skipped": result.skipped or 0,
        "not_run": result.not_run or 0,
    }


def get_bug_statistics(db: Session, project_id: int | None = None) -> dict:
    """Get bug counts by status, severity, and priority."""

    # Total bugs
    total_query = select(func.count(Bug.id))
    if project_id is not None:
        total_query = total_query.where(Bug.project_id == project_id)
    total_bugs = db.scalar(total_query) or 0

    # By status
    status_query = select(
        func.count(case((Bug.status == "OPEN", 1))).label("open"),
        func.count(case((Bug.status == "IN_PROGRESS", 1))).label("in_progress"),
        func.count(case((Bug.status == "RESOLVED", 1))).label("resolved"),
        func.count(case((Bug.status == "CLOSED", 1))).label("closed"),
        func.count(case((Bug.status == "REOPENED", 1))).label("reopened"),
    )
    if project_id is not None:
        status_query = status_query.where(Bug.project_id == project_id)
    status_result = db.execute(status_query).one()

    # By severity
    severity_query = select(
        func.count(case((Bug.severity == "TRIVIAL", 1))).label("trivial"),
        func.count(case((Bug.severity == "MINOR", 1))).label("minor"),
        func.count(case((Bug.severity == "MAJOR", 1))).label("major"),
        func.count(case((Bug.severity == "CRITICAL", 1))).label("critical"),
    )
    if project_id is not None:
        severity_query = severity_query.where(Bug.project_id == project_id)
    severity_result = db.execute(severity_query).one()

    # By priority
    priority_query = select(
        func.count(case((Bug.priority == "LOW", 1))).label("low"),
        func.count(case((Bug.priority == "MEDIUM", 1))).label("medium"),
        func.count(case((Bug.priority == "HIGH", 1))).label("high"),
        func.count(case((Bug.priority == "CRITICAL", 1))).label("critical"),
    )
    if project_id is not None:
        priority_query = priority_query.where(Bug.project_id == project_id)
    priority_result = db.execute(priority_query).one()

    return {
        "total": total_bugs,
        "by_status": {
            "open": status_result.open or 0,
            "in_progress": status_result.in_progress or 0,
            "resolved": status_result.resolved or 0,
            "closed": status_result.closed or 0,
            "reopened": status_result.reopened or 0,
        },
        "by_severity": {
            "trivial": severity_result.trivial or 0,
            "minor": severity_result.minor or 0,
            "major": severity_result.major or 0,
            "critical": severity_result.critical or 0,
        },
        "by_priority": {
            "low": priority_result.low or 0,
            "medium": priority_result.medium or 0,
            "high": priority_result.high or 0,
            "critical": priority_result.critical or 0,
        },
    }


def check_project_exists(db: Session, project_id: int) -> bool:
    """Check if a project exists."""
    return db.get(Project, project_id) is not None