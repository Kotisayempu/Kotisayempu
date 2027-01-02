# backend/app/schemas.py
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field, validator


# ----------------------------------------------------------------------
# Shared (base) schemas – not exposed directly via API
# ----------------------------------------------------------------------
class UserBase(BaseModel):
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=128)


class UserRead(UserBase):
    id: int
    created_at: datetime

    class Config:
        orm_mode = True


# ----------------------------------------------------------------------
# Auth token schema
# ----------------------------------------------------------------------
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: Optional[int] = None


# ----------------------------------------------------------------------
# Note schemas
# ----------------------------------------------------------------------
class NoteBase(BaseModel):
    title: str = Field(..., max_length=255)
    content: str = Field(..., description="HTML or markdown content")


class NoteCreate(NoteBase):
    pass


class NoteRead(NoteBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


# ----------------------------------------------------------------------
# File schemas
# ----------------------------------------------------------------------
class FileBase(BaseModel):
    original_name: str = Field(..., max_length=255)
    mime_type: str = Field(..., max_length=100)
    size: int = Field(..., ge=0)


class FileRead(FileBase):
    id: int
    filename: str
    uploaded_at: datetime

    class Config:
        orm_mode = True
