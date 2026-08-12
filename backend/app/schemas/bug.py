from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.enums import BugPriority, BugSeverity, BugStatus


class BugCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=5000)
    project_id: int = Field(gt=0)
    test_case_id: int | None = Field(default=None, gt=0)
    test_run_id: int | None = Field(default=None, gt=0)
    assignee_id: int | None = Field(default=None, gt=0)
    priority: BugPriority
    severity: BugSeverity

    @field_validator("title", mode="before")
    @classmethod
    def strip_title(cls, v: str) -> str:
        return v.strip() if isinstance(v, str) else v

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, v: str) -> str:
        if not v:
            raise ValueError("Title cannot be empty or contain only spaces")
        return v


class BugUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=5000)
    assignee_id: int | None = None
    priority: BugPriority | None = None
    severity: BugSeverity | None = None

    @field_validator("title", mode="before")
    @classmethod
    def strip_title(cls, v: str | None) -> str | None:
        return v.strip() if isinstance(v, str) else v

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, v: str | None) -> str | None:
        if v is not None and not v:
            raise ValueError("Title cannot be empty or contain only spaces")
        return v


class BugStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: BugStatus


class BugAssigneeUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    assignee_id: int | None = None

    @field_validator("assignee_id")
    @classmethod
    def validate_assignee_id(cls, v: int | None) -> int | None:
        if v is not None and v <= 0:
            raise ValueError("assignee_id must be positive")
        return v


class BugRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    project_id: int
    test_case_id: int | None
    test_run_id: int | None
    reporter_id: int
    assignee_id: int | None
    priority: BugPriority
    severity: BugSeverity
    status: BugStatus
    created_at: datetime
    updated_at: datetime


class BugListResponse(BaseModel):
    items: list[BugRead]
    total: int
    page: int
    page_size: int
    pages: int