from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List
import os, shutil

import app.models as models
import app.schemas as schemas
import app.crud as crud
from app.database import SessionLocal, engine
from app.database import Base

router = APIRouter()

# Garante que as tabelas existam
Base.metadata.create_all(bind=engine)

UPLOAD_DIR = "uploads"
COVERS_DIR = os.path.join(UPLOAD_DIR, "covers")
PAGES_DIR = os.path.join(UPLOAD_DIR, "pages")
os.makedirs(COVERS_DIR, exist_ok=True)
os.makedirs(PAGES_DIR, exist_ok=True)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------- MANGAS ----------

@router.get("/mangas/", response_model=List[schemas.MangaOut])
def list_mangas(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_mangas(db, skip=skip, limit=limit)


@router.post("/mangas/", response_model=schemas.MangaOut)
def create_manga(
    title: str = Form(...),
    description: str = Form(None),
    author: str = Form(None),
    status: str = Form("ongoing"),
    cover: UploadFile = File(None),
    db: Session = Depends(get_db),
):
    cover_path = None
    if cover:
        cover_path = os.path.join(COVERS_DIR, cover.filename)
        with open(cover_path, "wb") as buffer:
            shutil.copyfileobj(cover.file, buffer)

    manga_in = schemas.MangaCreate(
        title=title,
        description=description,
        author=author,
        status=status,
        cover_image=cover_path,
    )
    return crud.create_manga(db, manga_in)


@router.get("/mangas/{manga_id}", response_model=schemas.MangaOut)
def get_manga(manga_id: int, db: Session = Depends(get_db)):
    db_manga = crud.get_manga(db, manga_id)
    if not db_manga:
        raise HTTPException(status_code=404, detail="Manga not found")
    return db_manga


@router.put("/mangas/{manga_id}", response_model=schemas.MangaOut)
def update_manga_endpoint(
    manga_id: int,
    title: str = Form(None),
    description: str = Form(None),
    author: str = Form(None),
    status: str = Form(None),
    cover: UploadFile = File(None),
    db: Session = Depends(get_db),
):
    db_manga = crud.get_manga(db, manga_id)
    if not db_manga:
        raise HTTPException(status_code=404, detail="Manga not found")

    update_data = {}
    if title is not None:
        update_data["title"] = title
    if description is not None:
        update_data["description"] = description
    if author is not None:
        update_data["author"] = author
    if status is not None:
        update_data["status"] = status
    if cover:
        cover_path = os.path.join(COVERS_DIR, cover.filename)
        with open(cover_path, "wb") as buffer:
            shutil.copyfileobj(cover.file, buffer)
        update_data["cover_image"] = cover_path

    manga_in = schemas.MangaCreate(**update_data)
    return crud.update_manga(db, manga_id, manga_in)


@router.delete("/mangas/{manga_id}")
def delete_manga_endpoint(manga_id: int, db: Session = Depends(get_db)):
    success = crud.delete_manga(db, manga_id)
    if not success:
        raise HTTPException(status_code=404, detail="Manga not found")
    return {"detail": "Manga deleted"}


# ---------- IMAGENS DE CAPA ----------

@router.get("/covers/{filename}")
def get_cover(filename: str):
    file_path = os.path.join(COVERS_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Cover not found")
    return FileResponse(file_path)


# ---------- CAPITULOS ----------

@router.post("/mangas/{manga_id}/chapters/", response_model=schemas.ChapterOut)
def create_chapter_endpoint(
    manga_id: int,
    title: str = Form(...),
    chapter_number: int = Form(...),
    db: Session = Depends(get_db),
):
    db_manga = crud.get_manga(db, manga_id)
    if not db_manga:
        raise HTTPException(status_code=404, detail="Manga not found")

    chapter_in = schemas.ChapterCreate(title=title, chapter_number=chapter_number)
    return crud.create_chapter(db, chapter_in, manga_id)


@router.get("/mangas/{manga_id}/chapters/", response_model=List[schemas.ChapterOut])
def list_chapters(manga_id: int, db: Session = Depends(get_db)):
    db_manga = crud.get_manga(db, manga_id)
    if not db_manga:
        raise HTTPException(status_code=404, detail="Manga not found")
    return crud.get_chapters_by_manga(db, manga_id)


@router.delete("/chapters/{chapter_id}")
def delete_chapter_endpoint(chapter_id: int, db: Session = Depends(get_db)):
    success = crud.delete_chapter(db, chapter_id)
    if not success:
        raise HTTPException(status_code=404, detail="Chapter not found")
    return {"detail": "Chapter deleted"}


# ---------- PAGINAS ----------

@router.post("/chapters/{chapter_id}/pages/", response_model=schemas.PageOut)
def create_page_endpoint(
    chapter_id: int,
    page_number: int = Form(...),
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    db_chapter = crud.get_chapter(db, chapter_id)
    if not db_chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")

    image_path = os.path.join(PAGES_DIR, image.filename)
    with open(image_path, "wb") as buffer:
        shutil.copyfileobj(image.file, buffer)

    page_in = schemas.PageCreate(
        chapter_id=chapter_id,
        page_number=page_number,
        image_url=image_path,
    )
    return crud.create_page(db, page_in)


@router.get("/chapters/{chapter_id}/pages/", response_model=List[schemas.PageOut])
def list_pages(chapter_id: int, db: Session = Depends(get_db)):
    db_chapter = crud.get_chapter(db, chapter_id)
    if not db_chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")
    return crud.get_pages_by_chapter(db, chapter_id)


@router.get("/pages/{page_id}/image")
def get_page_image(page_id: int, db: Session = Depends(get_db)):
    db_page = crud.get_page(db, page_id)
    if not db_page:
        raise HTTPException(status_code=404, detail="Page not found")
    file_path = db_page.image_url
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Image file not found")
    return FileResponse(file_path)


@router.delete("/pages/{page_id}")
def delete_page_endpoint(page_id: int, db: Session = Depends(get_db)):
    success = crud.delete_page(db, page_id)
    if not success:
        raise HTTPException(status_code=404, detail="Page not found")
    return {"detail": "Page deleted"}
