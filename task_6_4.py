"""
Task 6.4 – JWT authentication.

POST /login             → returns access_token (JWT)
GET  /protected_resource → requires Bearer token in Authorization header
"""

from datetime import datetime, timedelta, timezone

import jwt
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel

app = FastAPI(title="Task 6.4 – JWT Auth")

SECRET_KEY = "super-secret-jwt-key-change-in-production"
ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 30

# Fake user store (plain passwords for demo only)
FAKE_USERS = {
    "john_doe": "securepassword123",
    "alice": "alicepass",
}


# ── Helpers ──────────────────────────────────────────────────────────────────

def authenticate_user(username: str, password: str) -> bool:
    stored = FAKE_USERS.get(username)
    if stored is None:
        return False
    return stored == password


def create_access_token(subject: str, expires_delta: timedelta | None = None) -> str:
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=TOKEN_EXPIRE_MINUTES)
    )
    payload = {"sub": subject, "exp": expire}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


# ── Pydantic models ──────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    username: str
    password: str


# ── Routes ───────────────────────────────────────────────────────────────────

@app.post("/login")
def login(data: LoginRequest):
    if not authenticate_user(data.username, data.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token(subject=data.username)
    return {"access_token": token}


@app.get("/protected_resource")
def protected_resource(request: Request):
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")

    token = auth_header.removeprefix("Bearer ").strip()
    payload = decode_token(token)  # raises 401 if invalid

    return {"message": "Access granted", "user": payload.get("sub")}
