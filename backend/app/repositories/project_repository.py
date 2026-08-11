from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.project import Project


def get_by_id(db: Session, project_id: int) -> Project | None:
    return db.get(Project, project_id)


def get_by_key(db: Session, key: str) -> Project | None:
    return db.scalar(select(Project).where(Project.key == key))


def list_projects(
    db: Session,
    *,
    page: int,
    page_size: int,
    search: str | None = None,
) -> tuple[list[Project], int, int]:
    query = select(Project)
    count_query = select(func.count(Project.id))

    if search:
        search = search.strip()

    if search:
        pattern = f"%{search}%"
        condition = or_(
            Project.name.ilike(pattern),
            Project.key.ilike(pattern),
        )

        query = query.where(condition)
        count_query = count_query.where(condition)

    total = db.scalar(count_query) or 0

    items = db.scalars(
        query.order_by(Project.created_at.desc(), Project.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()

    pages = (total + page_size - 1) // page_size if total > 0 else 0

    return list(items), total, pages


def create(db: Session, project: Project) -> Project:
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def save(db: Session, project: Project) -> Project:
    db.commit()
    db.refresh(project)
    return project


def delete(db: Session, project: Project) -> None:
    db.delete(project)
    db.commit()