from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.test_run_result import TestRunResult


def get_by_id(db: Session, result_id: int) -> TestRunResult | None:
    return db.get(TestRunResult, result_id)


def get_by_run_and_case(db: Session, test_run_id: int, test_case_id: int) -> TestRunResult | None:
    return db.scalar(
        select(TestRunResult).where(
            TestRunResult.test_run_id == test_run_id,
            TestRunResult.test_case_id == test_case_id,
        )
    )


def list_by_run(db: Session, test_run_id: int) -> list[TestRunResult]:
    return list(
        db.scalars(
            select(TestRunResult)
            .where(TestRunResult.test_run_id == test_run_id)
            .order_by(TestRunResult.id)
        ).all()
    )


def create(db: Session, result: TestRunResult) -> TestRunResult:
    db.add(result)
    db.commit()
    db.refresh(result)
    return result


def save(db: Session, result: TestRunResult) -> TestRunResult:
    db.commit()
    db.refresh(result)
    return result


def delete(db: Session, result: TestRunResult) -> None:
    db.delete(result)
    db.commit()