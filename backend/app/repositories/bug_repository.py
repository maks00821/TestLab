from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.bug import Bug


def get_by_id(db: Session, bug_id: int) -> Bug | None:
    return db.get(Bug, bug_id)


def list_bugs(
    db: Session,
    *,
    page: int,
    page_size: int,
    project_id: int | None = None,
    test_case_id: int | None = None,
    test_run_id: int | None = None,
    reporter_id: int | None = None,
    assignee_id: int | None = None,
    status: str | None = None,
    priority: str | None = None,
    severity: str | None = None,
    search: str | None = None,
) -> tuple[list[Bug], int, int]:
    query = select(Bug)
    count_query = select(func.count(Bug.id))

    if project_id is not None:
        query = query.where(Bug.project_id == project_id)
        count_query = count_query.where(Bug.project_id == project_id)
    if test_case_id is not None:
        query = query.where(Bug.test_case_id == test_case_id)
        count_query = count_query.where(Bug.test_case_id == test_case_id)
    if test_run_id is not None:
        query = query.where(Bug.test_run_id == test_run_id)
        count_query = count_query.where(Bug.test_run_id == test_run_id)
    if reporter_id is not None:
        query = query.where(Bug.reporter_id == reporter_id)
        count_query = count_query.where(Bug.reporter_id == reporter_id)
    if assignee_id is not None:
        query = query.where(Bug.assignee_id == assignee_id)
        count_query = count_query.where(Bug.assignee_id == assignee_id)
    if status is not None:
        query = query.where(Bug.status == status)
        count_query = count_query.where(Bug.status == status)
    if priority is not None:
        query = query.where(Bug.priority == priority)
        count_query = count_query.where(Bug.priority == priority)
    if severity is not None:
        query = query.where(Bug.severity == severity)
        count_query = count_query.where(Bug.severity == severity)

    if search:
        search = search.strip()
        if search:
            pattern = f"%{search}%"
            condition = or_(Bug.title.ilike(pattern), Bug.description.ilike(pattern))
            query = query.where(condition)
            count_query = count_query.where(condition)

    total = db.scalar(count_query) or 0

    items = db.scalars(
        query.order_by(Bug.created_at.desc(), Bug.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()

    pages = (total + page_size - 1) // page_size if total > 0 else 0

    return list(items), total, pages


def create(db: Session, bug: Bug) -> Bug:
    db.add(bug)
    db.commit()
    db.refresh(bug)
    return bug


def save(db: Session, bug: Bug) -> Bug:
    db.commit()
    db.refresh(bug)
    return bug


def delete(db: Session, bug: Bug) -> None:
    db.delete(bug)
    db.commit()