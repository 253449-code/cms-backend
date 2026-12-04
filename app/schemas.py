from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PostCreate(BaseModel):
    title: str
    slug: str
    content: str
    author: str
    is_published: bool = False


class PostUpdate(BaseModel):
    title: str | None = None
    slug: str | None = None
    content: str | None = None
    author: str | None = None
    is_published: bool | None = None


class PostResponse(BaseModel):
    id: int
    title: str
    slug: str
    content: str
    author: str
    is_published: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SectionCreate(BaseModel):
    key_name: str
    title: str
    subtitle: str | None = None
    content: str | None = None
    order: int = 0
    is_active: bool = True


class SectionUpdate(BaseModel):
    key_name: str | None = None
    title: str | None = None
    subtitle: str | None = None
    content: str | None = None
    order: int | None = None
    is_active: bool | None = None


class SectionResponse(BaseModel):
    id: int
    key_name: str
    title: str
    subtitle: str | None
    content: str | None
    order: int
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
