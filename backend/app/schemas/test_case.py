from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.enums import TestCasePriority, TestCaseStatus


class TestCaseCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    project_id: int = Field(gt=0)
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    priority: TestCasePriority
    status: TestCaseStatus = TestCaseStatus.DRAFT
    preconditions: str | None = None
    expected_result: str = Field(min_length=1)

    @field_validator("title", mode="before")
    @classmethod
    def strip_title(cls, value: str) -> str:
        return value.strip() if isinstance(value, str) else value

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, value: str) -> str:
        if not value:
            raise ValueError("Title cannot be empty or contain only spaces")
        return value

    @field_validator("expected_result", mode="before")
    @classmethod
    def strip_expected_result(cls, value: str) -> str:
        return value.strip() if isinstance(value, str) else value

    @field_validator("expected_result")
    @classmethod
    def expected_result_not_blank(cls, value: str) -> str:
        if not value:
            raise ValueError("Expected result cannot be empty or contain only spaces")
        return value


class TestCaseUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    priority: TestCasePriority | None = None
    status: TestCaseStatus | None = None
    preconditions: str | None = None
    expected_result: str | None = Field(default=None, min_length=1)

    @field_validator("title", mode="before")
    @classmethod
    def strip_title(cls, value: str | None) -> str | None:
        return value.strip() if isinstance(value, str) else value

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, value: str | None) -> str | None:
        if value is not None and not value:
            raise ValueError("Title cannot be empty or contain only spaces")
        return value

    @field_validator("expected_result", mode="before")
    @classmethod
    def strip_expected_result(cls, value: str | None) -> str | None:
        return value.strip() if isinstance(value, str) else value

    @field_validator("expected_result")
    @classmethod
    def expected_result_not_blank(cls, value: str | None) -> str | None:
        if value is not None and not value:
            raise ValueError("Expected result cannot be empty or contain only spaces")
        return value


class TestCaseRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    title: str
    description: str | None
    priority: TestCasePriority
    status: TestCaseStatus
    preconditions: str | None
    expected_result: str
    author_id: int
    created_at: datetime
    updated_at: datetime


class TestCaseListResponse(BaseModel):
    items: list[TestCaseRead]
    total: int
    page: int
    page_size: int
    pages: int