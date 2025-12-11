# app/schemas.py
from __future__ import annotations
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, EmailStr

class AuthorBase(BaseModel):
    name: str
    email: EmailStr

    model_config = {
        "from_attributes": True,  # Pydantic v2: read attributes from ORM objects
    }

class AuthorCreate(AuthorBase):
    pass

class AuthorRead(AuthorBase):
    id: int

class PostBase(BaseModel):
    title: str
    body: str

    model_config = {
        "from_attributes": True,
    }

class PostCreate(PostBase):
    author_id: int

class PostRead(PostBase):
    id: int
    created_at: Optional[datetime]  # accept real datetime values
    author_id: int
    author: Optional[AuthorRead] = None
