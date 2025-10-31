from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas
from typing import List

router = APIRouter(prefix="/blogs", tags=["blogs"])

@router.get("/", response_model=List[schemas.BlogOut])
def get_all_blogs(db: Session = Depends(get_db)):
    return db.query(models.Blog).all()

@router.get("/{genre}", response_model=List[schemas.BlogOut])
def get_blogs_by_genre(genre: str, db: Session = Depends(get_db)):
    return db.query(models.Blog).filter(models.Blog.genre.ilike(f"%{genre}%")).all()

@router.post("/", response_model=schemas.BlogOut)
def add_blog(payload: schemas.BlogIn, db: Session = Depends(get_db)):
    item = models.Blog(**payload.dict())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item
