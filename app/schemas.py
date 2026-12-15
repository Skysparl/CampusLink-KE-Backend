from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str = Field(min_length=2, max_length=120)
    school: str | None = Field(default=None, max_length=150)
    course: str | None = Field(default=None, max_length=150)
    year_of_study: int | None = Field(default=None, ge=1, le=8)

    @field_validator("password")
    @classmethod
    def check_password_strength(cls, value: str) -> str:
        if len(value.encode("utf-8")) > 72:
            raise ValueError("Password must be at most 72 bytes long")
        if not any(ch.isalpha() for ch in value) or not any(ch.isdigit() for ch in value):
            raise ValueError("Password must contain at least one letter and one number")
        return value

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "wanjiku@students.uonbi.ac.ke",
                "password": "Campus2026",
                "full_name": "Wanjiku Kamau",
                "school": "University of Nairobi",
                "course": "Computer Science",
                "year_of_study": 2,
            }
        }
    )


class UserLogin(BaseModel):
    email: EmailStr
    password: str

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "wanjiku@students.uonbi.ac.ke",
                "password": "Campus2026",
            }
        }
    )


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: str
    school: str | None = None
    course: str | None = None
    year_of_study: int | None = None
    skills: str | None = None
    looking_for: str | None = None
    is_active: bool
    created_at: datetime

model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"