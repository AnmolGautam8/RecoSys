from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from ...utils.movie_recommendations import get_movie_recommendations
from ...utils.ai_summary import summarizer
import re

router = APIRouter(prefix="/recommendations", tags=["recommendations"])

class RecommendationRequest(BaseModel):
    query: str

def extract_genre_from_query(query: str) -> Optional[str]:
    """Extract genre from the query string."""
    # List of genres from our movies.csv
    genres = ["Romance", "Sci-Fi", "Horror", "Action", "Adventure", 
             "Comedy", "Drama", "Animation", "Thriller"]
    query_lower = query.lower()
    for genre in genres:
        if genre.lower() in query_lower:
            return genre
    return None

class RecommendationResponse(BaseModel):
    results: List[Dict[str, str]]
    summary: str
    message: Optional[str] = None
    category: Optional[str] = None
    genre: Optional[str] = None

    class Config:
        schema_extra = {
            "example": {
                "query": "recommend me some sci-fi movies",
                "results": [
                    {
                        "title": "Inception",
                        "description": "A thief who steals corporate secrets...",
                        "image": "https://image.tmdb.org/t/p/w500/...",
                        "link": "https://www.themoviedb.org/movie/27205"
                    }
                ],
                "summary": "Based on your interest in sci-fi movies, I think you'll love Inception. It's a mind-bending sci-fi thriller that combines stunning visuals with a complex plot about dreams within dreams.",
                "category": "movies",
                "genre": "sci-fi"
            }
        }

@router.post("/", response_model=RecommendationResponse)
async def recommend(request: RecommendationRequest) -> Dict[str, Any]:
    """
    Get personalized recommendations based on a natural language query.
    
    Example queries:
    - "recommend me some romantic movies"
    - "show me sci-fi movies"
    - "I want to watch horror movies"
    """
    if not request.query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    # Extract genre from query
    genre = extract_genre_from_query(request.query)
    print(f"[DEBUG] Extracted genre: {genre}")
    results = get_movie_recommendations(request.query, genre)
    print(f"[DEBUG] Number of results: {len(results)}")
    if not results:
        raise HTTPException(
            status_code=404,
            detail=f"No movies found for genre: {genre}" if genre else "No movies found"
        )
    response = {
        "results": results,
        "category": "movies",
        "genre": genre,
        "message": f"Found {len(results)} {genre.lower() if genre else ''} movies"
    }
    summary = summarizer.generate_summary(request.query, results)
    response['summary'] = summary
    return response
