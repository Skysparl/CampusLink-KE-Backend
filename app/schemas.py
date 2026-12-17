from datetime import datetime
import re

from pydantic import AliasChoices, BaseModel, ConfigDict, EmailStr, Field, field_validator


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str = Field(
        min_length=2,
        max_length=120,
        validation_alias=AliasChoices("full_name", "fullName"),
    )
    school: str | None = Field(default=None, max_length=150)
    course: str | None = Field(default=None, max_length=150)
 fix/camelcase-register-alias
    year_of_study: int | None = Field(
        default=None,
        ge=1,
        le=8,
        validation_alias=AliasChoices("year_of_study", "yearOfStudy"),
    )
    skills: str | None = Field(
        default=None,
        validation_alias=AliasChoices("skills", "fieldOfStudy"),
    )

    @field_validator("year_of_study", mode="before")
    @classmethod
    def parse_year_of_study(cls, value):
        if isinstance(value, str):
            digits = re.sub(r"\D", "", value)
            return int(digits) if digits else None
        return value
      
    field_of_study: str | None = Field(default=None, max_length=80)
    year_of_study: int | None = Field(default=None, ge=1, le=8)
main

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
    field_of_study: str | None = None
    year_of_study: int | None = None
    skills: str | None = None
    looking_for: str | None = None
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserUpdate(BaseModel):
    """Fields a student may change. Email, role and status are deliberately left out."""

    full_name: str = Field(default=None, min_length=2, max_length=120)
    school: str | None = Field(default=None, max_length=150)
    course: str | None = Field(default=None, max_length=150)
    field_of_study: str | None = Field(default=None, max_length=80)
    year_of_study: int | None = Field(default=None, ge=1, le=8)
    skills: str | None = Field(default=None, max_length=1000)
    looking_for: str | None = Field(default=None, max_length=50)


class UserPublic(BaseModel):
    id: int
    full_name: str
    school: str | None = None
    course: str | None = None
    field_of_study: str | None = None
    year_of_study: int | None = None
    skills: str | None = None
    looking_for: str | None = None

    model_config = ConfigDict(from_attributes=True)


class UserListResponse(BaseModel):
    items: list[UserPublic]
    total: int
    limit: int
    offset: int
    page: int
    total_pages: int
    has_next: bool
    has_previous: bool


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class PostCreate(BaseModel):
    post_type: str = Field(default="idea", max_length=30)
    title: str = Field(min_length=3, max_length=150)
    content: str = Field(min_length=10)
    roles_needed: str | None = Field(default=None, max_length=200)


class PostUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=150)
    content: str | None = Field(default=None, min_length=10)
    roles_needed: str | None = Field(default=None, max_length=200)
    status: str | None = Field(default=None, max_length=20)


class PostOut(BaseModel):
    id: int
    author_id: int
    post_type: str
    title: str
    content: str
    roles_needed: str | None = None
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ConnectionCreate(BaseModel):
    receiver_id: int
    post_id: int | None = None
    message: str | None = Field(default=None, max_length=500)


class ConnectionRespond(BaseModel):
    status: str = Field(pattern="^(accepted|rejected)$")


class ConnectionOut(BaseModel):
    id: int
    requester_id: int
    receiver_id: int
    post_id: int | None = None
    message: str | None = None
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CommunityCreate(BaseModel):
    name: str = Field(min_length=3, max_length=120)
    school: str = Field(default="National", max_length=120)
    category: str = Field(min_length=2, max_length=60)
    description: str | None = None


class CommunityOut(BaseModel):
    id: int
    name: str
    school: str
    category: str
    description: str | None = None
    created_by: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CommunityMemberOut(BaseModel):
    id: int
    user_id: int
    community_id: int
    role: str
    joined_at: datetime

    model_config = ConfigDict(from_attributes=True)


class OpportunityCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    organization: str = Field(min_length=2, max_length=150)
    opportunity_type: str = Field(max_length=50)
    location: str = Field(default="Nairobi / Remote", max_length=120)
    application_url: str = Field(max_length=500)
    deadline: datetime


class OpportunityOut(BaseModel):
    id: int
    title: str
    organization: str
    opportunity_type: str
    location: str
    application_url: str
    deadline: datetime
    is_verified: bool
    posted_by: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)