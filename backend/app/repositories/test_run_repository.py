from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.test_run import TestRun


def get_by_id(db: Session, test_run_id: int) -> TestRun | None:
    return db.get(TestRun, test_run_id)


def list_test_runs(
    db: Session,
    *,
    page: int,
    page_size: int,
    project_id: int | None = None,
    status: str | None = None,
    search: str | None = None,
) -> tuple[list[TestRun], int, int]:
    query = select(TestRun)
    count_query = select(func.count(TestRun.id))

    if project_id is not None:
        query = query.where(TestRun.project_id == project_id)
        count_query = count_query.where(TestRun.project_id == project_id)

    if status is not None:
        query = query.where(TestRun.status == status)
        count_query = count_query.where(TestRun.status == status)

    if search:
        search = search.strip()
        if search:
            pattern = f"%{search}%"
            condition = TestRun.name.ilike(pattern)
            query = query.where(condition)
            count_query = count_query.where(condition)

    total = db.scalar(count_query) or 0

    items = db.scalars(
        query.order_by(TestRun.created_at.desc(), TestRun.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()

    pages = (total + page_size - 1) // page_size if total > 0 else 0

    return list(items), total, pages


def create(db: Session, test_run: TestRun) -> TestRun:
    db.add(test_run)
    db.commit()
    db.refresh(test_run)
    return test_run


def save(db: Session, test_run: TestRun) -> TestRun:
    db.commit()
    db.refresh(test_run)
    return test_run


def delete(db: Session, test_run: TestRun) -> None:
    db.delete(test_run)
    db.commit()