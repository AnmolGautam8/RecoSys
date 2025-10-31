import pandas as pd
from typing import List, Dict, Optional, Any
import os
from pathlib import Path

def load_movies() -> pd.DataFrame:
    """Load movies from CSV file."""
    try:
        # First try the direct path
        csv_path = Path(__file__).parent.parent / 'movies.csv'
        if not csv_path.exists():
            # Try the backup location
            csv_path = Path(__file__).parent.parent.parent / 'movies.csv'
        return pd.read_csv(csv_path)
    except Exception as e:
        print(f"Error loading movies.csv: {str(e)}")
        return pd.DataFrame(columns=['title', 'genre', 'description'])

def get_movie_recommendations(query: str, genre: Optional[str] = None) -> List[Dict[str, Any]]:
    """Get movie recommendations based on query and genre."""
    # Load movies
    movies_df = load_movies()
    
    # Convert genre to lower for case-insensitive match
    if genre:
        filtered_df = movies_df[movies_df['genre'].str.lower() == genre.lower()]
    else:
        filtered_df = movies_df
    
    # If no movies found for the genre, return empty list
    if len(filtered_df) == 0:
        return []
    
    # Convert to list of dictionaries
    recommendations = filtered_df.to_dict('records')
    
    # Add placeholder image and link fields required by the frontend
    for movie in recommendations:
        movie['image'] = f"https://api.lorem.space/image/movie?w=500&h=750&hash={hash(movie['title'])}"
        movie['link'] = f"/movies/{movie['title'].lower().replace(' ', '-')}"
    
    return recommendations