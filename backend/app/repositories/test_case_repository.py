from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.test_case import TestCase


def get_by_id(db: Session, test_case_id: int) -> TestCase | None:
    return db.get(TestCase, test_case_id)


def list_test_cases(
    db: Session,
    *,
    page: int,
    page_size: int,
    project_id: int | None = None,
    status: str | None = None,
    priority: str | None = None,
    search: str | None = None,
) -> tuple[list[TestCase], int, int]:
    query = select(TestCase)
    count_query = select(func.count(TestCase.id))

    if project_id is not None:
        query = query.where(TestCase.project_id == project_id)
        count_query = count_query.where(TestCase.project_id == project_id)

    if status is not None:
        query = query.where(TestCase.status == status)
        count_query = count_query.where(TestCase.status == status)

    if priority is not None:
        query = query.where(TestCase.priority == priority)
        count_query = count_query.where(TestCase.priority == priority)

    if search:
        search = search.strip()
        if search:
            pattern = f"%{search}%"
            condition = TestCase.title.ilike(pattern)
            query = query.where(condition)
            count_query = count_query.where(condition)

    total = db.scalar(count_query) or 0

    items = db.scalars(
        query.order_by(TestCase.created_at.desc(), TestCase.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()

    pages = (total + page_size - 1) // page_size if total > 0 else 0

    return list(items), total, pages


def create(db: Session, test_case: TestCase) -> TestCase:
    db.add(test_case)
    db.commit()
    db.refresh(test_case)
    return test_case


def save(db: Session, test_case: TestCase) -> TestCase:
    db.commit()
    db.refresh(test_case)
    return test_case


def delete(db: Session, test_case: TestCase) -> None:
    db.delete(test_case)
    db.commit()