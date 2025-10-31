from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas
from typing import List

router = APIRouter(prefix="/movies", tags=["movies"])

@router.get("/", response_model=List[schemas.MovieOut])
def get_all_movies(db: Session = Depends(get_db)):
    return db.query(models.Movie).all()

@router.get("/{genre}", response_model=List[schemas.MovieOut])
def get_movies_by_genre(genre: str, db: Session = Depends(get_db)):
    return db.query(models.Movie).filter(models.Movie.genre.ilike(f"%{genre}%")).all()

@router.post("/", response_model=schemas.MovieOut)
def add_movie(payload: schemas.MovieIn, db: Session = Depends(get_db)):
    item = models.Movie(**payload.dict())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item
