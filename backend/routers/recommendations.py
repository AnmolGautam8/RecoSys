from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from data.database import RECOMMENDATIONS
from utils.jwt_handler import require_token
from utils.recommendation_engine import get_recommendations
from data import recommendations as rec

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.get("/")
def get_all() -> List[Dict[str, Any]]:
    return RECOMMENDATIONS


@router.get("/by-id/{item_id}")
def get_by_id(item_id: int) -> Dict[str, Any]:
    for item in RECOMMENDATIONS:
        if item["id"] == item_id:
            return item
    raise HTTPException(status_code=404, detail="Recommendation not found")


@router.post("/")
def create(item: Dict[str, Any]) -> Dict[str, Any]:
    # naive create: auto id
    next_id = max([r["id"] for r in RECOMMENDATIONS] or [100]) + 1
    item["id"] = next_id
    RECOMMENDATIONS.append(item)
    return item


@router.get("/secure")
def secure_list(_: dict = require_token) -> List[Dict[str, Any]]:
    # Returns the same as public list, but requires a valid token
    return RECOMMENDATIONS


@router.get("/{category}")
def recommend_for_user(category: str, username: str) -> List[Dict[str, Any]]:
    if category.lower() not in {"movies", "books", "blogs", "products", "comics"}:
        raise HTTPException(status_code=400, detail="Unsupported category")
    items = get_recommendations(username=username, category=category)
    if not items:
        raise HTTPException(status_code=404, detail="No recommendations found for user/category")
    return items


@router.get("/trending")
def trending() -> List[Dict[str, Any]]:
    # simple top by rating across categories where available
    all_items: List[Dict[str, Any]] = []
    for m in rec.movies:
        all_items.append({"type": "movie", **m})
    for b in rec.books:
        all_items.append({"type": "book", **b})
    # blogs/products may not have rating; give them baseline
    for bl in rec.blogs:
        all_items.append({"type": "blog", **bl, "rating": 3.5})
    for p in rec.products:
        all_items.append({"type": "product", **p, "rating": 4.0})
    all_items.sort(key=lambda x: x.get("rating", 0), reverse=True)
    return all_items[:10]
