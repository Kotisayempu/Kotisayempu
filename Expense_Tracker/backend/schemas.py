from pydantic import BaseModel
from typing import Optional, List

class UserBase(BaseModel):
    username: str
    password: str

class UserCreate(UserBase):
    pass

class UserOut(BaseModel):
    id: int
    username: str

    class Config:
        from_attributes = True

class ContentBase(BaseModel):
    title: str
    content_type: str # 'text', 'image', 'file'
    data: str

class ContentCreate(ContentBase):
    pass

class ContentOut(BaseModel):
    id: int
    title: str
    content_type: str
    data: str
    file_path: Optional[str] = None

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
