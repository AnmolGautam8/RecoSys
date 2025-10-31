from pydantic import BaseModel
from typing import Optional

class BaseItem(BaseModel):
    title: str
    genre: Optional[str] = None
    rating: Optional[float] = 0
    description: Optional[str] = ""

class MovieIn(BaseItem):
    pass

class MovieOut(BaseItem):
    id: int
    class Config:
        from_attributes = True

class BookIn(BaseItem):
    pass

class BookOut(BaseItem):
    id: int
    class Config:
        from_attributes = True

class BlogIn(BaseItem):
    pass

class BlogOut(BaseItem):
    id: int
    class Config:
        from_attributes = True

class ProductIn(BaseItem):
    pass

class ProductOut(BaseItem):
    id: int
    class Config:
        from_attributes = True
