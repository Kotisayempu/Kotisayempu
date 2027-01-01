from pydantic import BaseModel
from typing import Optional, List

class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str

class UserOut(UserBase):
    id: int
    class Config:
        from_attributes = True

class ContentCreate(BaseModel):
    title: str
    content_type: str
    data: Optional[str] = None

class ContentOut(BaseModel):
    id: int
    title: str
    content_type: str
    file_path: Optional[str]
    class Config:
        from_attributes = True
