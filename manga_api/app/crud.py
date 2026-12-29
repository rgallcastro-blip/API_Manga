from sqlalchemy.orm import Session
import app.models as models
import app.schemas as schemas


def get_manga(db: Session, manga_id: int):
    return db.query(models.Manga).filter(models.Manga.id == manga_id).first()


def get_manga_by_title(db: Session, title: str):
    return db.query(models.Manga).filter(models.Manga.title == title).first()


def get_mangas(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Manga).offset(skip).limit(limit).all()


def create_manga(db: Session, manga: schemas.MangaCreate):
    db_manga = models.Manga(**manga.model_dump())
    db.add(db_manga)
    db.commit()
    db.refresh(db_manga)
    return db_manga


def update_manga(db: Session, manga_id: int, manga: schemas.MangaCreate):
    db_manga = get_manga(db, manga_id)
    if not db_manga:
        return None
    for key, value in manga.model_dump(exclude_unset=True).items():
        setattr(db_manga, key, value)
    db.commit()
    db.refresh(db_manga)
    return db_manga


def delete_manga(db: Session, manga_id: int):
    db_manga = get_manga(db, manga_id)
    if not db_manga:
        return False
    db.delete(db_manga)
    db.commit()
    return True


def get_chapter(db: Session, chapter_id: int):
    return db.query(models.Chapter).filter(models.Chapter.id == chapter_id).first()


def get_chapters_by_manga(db: Session, manga_id: int, skip: int = 0, limit: int = 100):
    return (
        db.query(models.Chapter)
        .filter(models.Chapter.manga_id == manga_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def create_chapter(db: Session, chapter: schemas.ChapterCreate, manga_id: int):
    db_chapter = models.Chapter(**chapter.model_dump(), manga_id=manga_id)
    db.add(db_chapter)
    db.commit()
    db.refresh(db_chapter)
    return db_chapter


def delete_chapter(db: Session, chapter_id: int):
    db_chapter = get_chapter(db, chapter_id)
    if not db_chapter:
        return False
    db.delete(db_chapter)
    db.commit()
    return True


def get_page(db: Session, page_id: int):
    return db.query(models.Page).filter(models.Page.id == page_id).first()


def get_pages_by_chapter(db: Session, chapter_id: int, skip: int = 0, limit: int = 100):
    return (
        db.query(models.Page)
        .filter(models.Page.chapter_id == chapter_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def create_page(db: Session, page: schemas.PageCreate):
    db_page = models.Page(**page.model_dump())
    db.add(db_page)
    db.commit()
    db.refresh(db_page)
    return db_page


def delete_page(db: Session, page_id: int):
    db_page = get_page(db, page_id)
    if not db_page:
        return False
    db.delete(db_page)
    db.commit()
    return True
