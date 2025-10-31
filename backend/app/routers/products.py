from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas
from typing import List

router = APIRouter(prefix="/products", tags=["products"])

@router.get("/", response_model=List[schemas.ProductOut])
def get_all_products(db: Session = Depends(get_db)):
    return db.query(models.Product).all()

@router.get("/{genre}", response_model=List[schemas.ProductOut])
def get_products_by_genre(genre: str, db: Session = Depends(get_db)):
    return db.query(models.Product).filter(models.Product.genre.ilike(f"%{genre}%")).all()

@router.post("/", response_model=schemas.ProductOut)
def add_product(payload: schemas.ProductIn, db: Session = Depends(get_db)):
    item = models.Product(**payload.dict())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item
