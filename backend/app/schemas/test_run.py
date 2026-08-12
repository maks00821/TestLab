from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.enums import TestRunResultStatus, TestRunStatus


class TestRunCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    project_id: int = Field(gt=0)
    name: str = Field(min_length=1, max_length=200)
    description: str | None = None

    @field_validator("name", mode="before")
    @classmethod
    def strip_name(cls, value: str) -> str:
        return value.strip() if isinstance(value, str) else value

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, value: str) -> str:
        if not value:
            raise ValueError("Name cannot be empty or contain only spaces")
        return value


class TestRunUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    status: TestRunStatus | None = None

    @field_validator("name", mode="before")
    @classmethod
    def strip_name(cls, value: str | None) -> str | None:
        return value.strip() if isinstance(value, str) else value

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, value: str | None) -> str | None:
        if value is not None and not value:
            raise ValueError("Name cannot be empty or contain only spaces")
        return value


class TestRunRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    name: str
    description: str | None
    status: TestRunStatus
    started_at: datetime | None
    finished_at: datetime | None
    created_by: int
    created_at: datetime
    updated_at: datetime


class TestRunListResponse(BaseModel):
    items: list[TestRunRead]
    total: int
    page: int
    page_size: int
    pages: int


class TestRunResultCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    test_case_id: int = Field(gt=0)
    status: TestRunResultStatus = TestRunResultStatus.NOT_RUN
    actual_result: str | None = None
    comment: str | None = None


class TestRunResultUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: TestRunResultStatus | None = None
    actual_result: str | None = None
    comment: str | None = None


class TestRunResultRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    test_run_id: int
    test_case_id: int
    status: TestRunResultStatus
    actual_result: str | None
    comment: str | None
    started_at: datetime | None
    finished_at: datetime | None
    created_at: datetime
    updated_at: datetime