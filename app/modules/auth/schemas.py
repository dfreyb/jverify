from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field


# Shared fields between schemas
class UserBase(BaseModel):
    email: EmailStr
    full_name: str | None = None
    role: str = "user"
    status: bool = True


# Schema used when creating a user
class UserCreate(UserBase):
    pass  # no password since AD auth


# Schema used when updating a user
class UserUpdate(BaseModel):
    full_name: str | None = None
    role: str | None = None
    status: bool | None = None
    last_login: datetime | None = None


# Schema returned in responses
class UserRead(UserBase):
    id: UUID
    last_login: datetime | None = None
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
