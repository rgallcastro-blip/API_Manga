from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class PageBase(BaseModel):
    page_number: int
    image_url: str


class PageCreate(PageBase):
    chapter_id: int


class PageOut(PageBase):
    id: int
    chapter_id: int

    class Config:
        from_attributes = True


class ChapterBase(BaseModel):
    title: str
    chapter_number: int


class ChapterCreate(ChapterBase):
    pass


class ChapterOut(ChapterBase):
    id: int
    manga_id: int
    pages: List[PageOut] = []

    class Config:
        from_attributes = True


class MangaBase(BaseModel):
    title: str
    description: Optional[str] = None
    author: Optional[str] = None
    status: Optional[str] = "ongoing"


class MangaCreate(MangaBase):
    cover_image: Optional[str] = None


class MangaOut(MangaBase):
    id: int
    cover_image: Optional[str] = None
    chapters: List[ChapterOut] = []
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
