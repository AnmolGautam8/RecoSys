from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import Base, engine
from .routers import movies, books, blogs, products, recommendations
from .auth import github_oauth

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Recommendation System API", version="1.0.0")

origins = [
    "http://localhost:5173",
    "http://localhost:1234",
    "http://localhost:1235",
    "http://localhost:1236",
    "https://your-netlify-frontend.netlify.app",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"message": "AI Recommendation System API is running 🚀"}


app.include_router(movies.router)
app.include_router(books.router)
app.include_router(blogs.router)
app.include_router(products.router)
app.include_router(recommendations.router)
app.include_router(github_oauth.router)
