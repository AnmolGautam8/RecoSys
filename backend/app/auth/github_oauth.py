from fastapi import APIRouter, HTTPException
from fastapi.responses import RedirectResponse
from jose import jwt
import httpx
import os

router = APIRouter(prefix="/auth", tags=["Auth"])

GITHUB_CLIENT_ID = os.getenv("GITHUB_CLIENT_ID", "dummy_id")
GITHUB_CLIENT_SECRET = os.getenv("GITHUB_CLIENT_SECRET", "dummy_secret")
JWT_SECRET = os.getenv("JWT_SECRET", "supersecretjwtkey")

GITHUB_AUTHORIZE_URL = "https://github.com/login/oauth/authorize"
GITHUB_TOKEN_URL = "https://github.com/login/oauth/access_token"
GITHUB_USER_API = "https://api.github.com/user"

REDIRECT_URI = os.getenv("GITHUB_REDIRECT_URI", "http://localhost:8000/auth/callback")

@router.get("/login")
async def github_login():
    url = f"{GITHUB_AUTHORIZE_URL}?client_id={GITHUB_CLIENT_ID}&redirect_uri={REDIRECT_URI}&scope=read:user"
    return RedirectResponse(url)

@router.get("/callback")
async def github_callback(code: str):
    async with httpx.AsyncClient() as client:
        token_res = await client.post(
            GITHUB_TOKEN_URL,
            headers={"Accept": "application/json"},
            data={
                "client_id": GITHUB_CLIENT_ID,
                "client_secret": GITHUB_CLIENT_SECRET,
                "code": code,
            },
        )
        token_data = token_res.json()
        access_token = token_data.get("access_token")
        if not access_token:
            raise HTTPException(status_code=400, detail="GitHub token error")
        user_res = await client.get(
            GITHUB_USER_API,
            headers={"Authorization": f"token {access_token}"}
        )
        user_data = user_res.json()
        payload = {
            "username": user_data.get("login"),
            "avatar": user_data.get("avatar_url"),
            "id": user_data.get("id"),
        }
        token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")
        # Return token as JSON; optionally you could RedirectResponse to FE with ?token=
        return {"token": token, "user": payload}
