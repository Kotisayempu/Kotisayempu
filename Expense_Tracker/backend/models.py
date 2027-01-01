from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import Column, Integer
from database import Base
from typing import Optional

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    username: Mapped[str] = mapped_column(unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(nullable=False)
    
    # Relationship to content
    contents: Mapped[list["Content"]] = relationship("Content", back_populates="owner")

class Content(Base):
    __tablename__ = "contents"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(nullable=False)
    content_type: Mapped[str] = mapped_column(nullable=False) # 'text', 'image', 'file'
    data: Mapped[str] = mapped_column(nullable=False) # Stores text or file path
    file_path: Mapped[Optional[str]] = mapped_column(nullable=True) # Path for files/images
    owner_id: Mapped[int] = mapped_column(11, index=True)

    owner: Mapped["User"] = relationship("User", back_populates="contents")
