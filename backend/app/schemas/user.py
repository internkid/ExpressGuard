import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, field_validator


_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class UserCreate(BaseModel):
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        normalized = value.strip().lower()

        if len(normalized) > 254 or not _EMAIL_PATTERN.match(normalized):
            raise ValueError("Enter a valid email address")

        return normalized

    @field_validator("password")
    @classmethod
    def check_password(cls, value: str) -> str:
        if len(value) < 8:
            raise ValueError("Password must be at least 8 characters")

        if len(value) > 128:
            raise ValueError("Password must be at most 128 characters")

        return value


class UserResponse(BaseModel):
    id: int
    email: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)