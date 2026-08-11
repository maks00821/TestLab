import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

PROJECT_KEY_PATTERN = r"^[A-Z][A-Z0-9_]{1,9}$"


class ProjectCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=200)
    key: str = Field(min_length=2, max_length=10)
    description: str | None = Field(default=None, max_length=2000)

    @field_validator("name", mode="before")
    @classmethod
    def strip_name(cls, value: str) -> str:
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, value: str) -> str:
        if not value:
            raise ValueError("Project name cannot be empty or contain only spaces")
        return value

    @field_validator("key", mode="before")
    @classmethod
    def strip_key(cls, value: str) -> str:
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("key")
    @classmethod
    def validate_key(cls, value: str) -> str:
        if not re.match(PROJECT_KEY_PATTERN, value):
            raise ValueError(
                "Project key must start with A-Z and contain only uppercase letters, digits or underscores. "
                "Length must be between 2 and 10 characters."
            )
        return value

    @field_validator("description", mode="before")
    @classmethod
    def normalize_description(cls, value: str | None) -> str | None:
        if value is None:
            return None

        if isinstance(value, str):
            value = value.strip()

            if value == "":
                return None

        return value


class ProjectUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    is_active: bool | None = None

    @field_validator("name", mode="before")
    @classmethod
    def strip_name(cls, value: str | None) -> str | None:
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, value: str | None) -> str | None:
        if value is None:
            return value

        if not value:
            raise ValueError("Project name cannot be empty or contain only spaces")

        return value

    @field_validator("description", mode="before")
    @classmethod
    def normalize_description(cls, value: str | None) -> str | None:
        if value is None:
            return None

        if isinstance(value, str):
            value = value.strip()

            if value == "":
                return None

        return value


class ProjectRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    key: str
    description: str | None
    owner_id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


class ProjectListResponse(BaseModel):
    items: list[ProjectRead]
    total: int
    page: int
    page_size: int
    pages: int