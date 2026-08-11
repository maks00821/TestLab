from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import BadRequestError, ConflictError, NotFoundError
from app.models.project import Project
from app.models.user import User
from app.repositories import project_repository
from app.schemas.project import ProjectCreate, ProjectUpdate


class ProjectService:
    def __init__(self, db: Session):
        self.db = db

    def create_project(self, payload: ProjectCreate, current_user: User) -> Project:
        existing_project = project_repository.get_by_key(self.db, payload.key)

        if existing_project:
            raise ConflictError("Project with this key already exists")

        project = Project(
            name=payload.name,
            key=payload.key,
            description=payload.description,
            owner_id=current_user.id,
            is_active=True,
        )

        try:
            return project_repository.create(self.db, project)
        except IntegrityError:
            self.db.rollback()
            raise ConflictError("Project with this key already exists")

    def get_project(self, project_id: int) -> Project:
        project = project_repository.get_by_id(self.db, project_id)

        if project is None:
            raise NotFoundError("Project not found")

        return project

    def list_projects(
        self,
        *,
        page: int,
        page_size: int,
        search: str | None = None,
    ) -> dict:
        items, total, pages = project_repository.list_projects(
            self.db,
            page=page,
            page_size=page_size,
            search=search,
        )

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": pages,
        }

    def update_project(self, project_id: int, payload: ProjectUpdate) -> Project:
        project = self.get_project(project_id)

        data = payload.model_dump(exclude_unset=True)

        if "name" in data and data["name"] is None:
            raise BadRequestError("Project name cannot be set to null")

        for field, value in data.items():
            setattr(project, field, value)

        return project_repository.save(self.db, project)

    def delete_project(self, project_id: int) -> None:
        project = self.get_project(project_id)
        project_repository.delete(self.db, project)