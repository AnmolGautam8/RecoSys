from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas
from typing import List

router = APIRouter(prefix="/books", tags=["books"])

@router.get("/", response_model=List[schemas.BookOut])
def get_all_books(db: Session = Depends(get_db)):
    return db.query(models.Book).all()

@router.get("/{genre}", response_model=List[schemas.BookOut])
def get_books_by_genre(genre: str, db: Session = Depends(get_db)):
    return db.query(models.Book).filter(models.Book.genre.ilike(f"%{genre}%")).all()

@router.post("/", response_model=schemas.BookOut)
def add_book(payload: schemas.BookIn, db: Session = Depends(get_db)):
    item = models.Book(**payload.dict())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item
