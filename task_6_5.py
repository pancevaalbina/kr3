"""
Task 6.5 – JWT auth with /register, improved /login, rate limiting (slowapi).

POST /register          → 201 Created / 409 Conflict        (1 req/min per IP)
POST /login             → 200 access_token / 404 / 401      (5 req/min per IP)
GET  /protected_resource → 200 / 401
"""

import secrets
import time
from collections import defaultdict
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import FastAPI, HTTPException, Request
from passlib.context import CryptContext
from pydantic import BaseModel

app = FastAPI(title="Task 6.5 – JWT + Rate Limiting")

SECRET_KEY = "super-secret-jwt-key-change-in-production"
ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 30
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

fake_users_db: dict[str, str] = {}   # username -> hashed_password

# Simple in-memory rate limit store: key -> list[timestamp]
_rate_store: dict[str, list[float]] = defaultdict(list)


def _check_rate_limit(key: str, max_calls: int, window_seconds: int = 60):
    """Raise 429 if key exceeds max_calls in window_seconds."""
    now = time.time()
    calls = [t for t in _rate_store[key] if now - t < window_seconds]
    _rate_store[key] = calls
    if len(calls) >= max_calls:
        raise HTTPException(status_code=429, detail="Too many requests")
    _rate_store[key].append(now)


# ── Helpers ──────────────────────────────────────────────────────────────────

def _find_user(username: str) -> str | None:
    for stored, hashed in fake_users_db.items():
        if secrets.compare_digest(stored.encode(), username.encode()):
            return hashed
    return None


def _create_token(username: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=TOKEN_EXPIRE_MINUTES)
    return jwt.encode({"sub": username, "exp": expire}, SECRET_KEY, algorithm=ALGORITHM)


def _decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


# ── Routes ───────────────────────────────────────────────────────────────────

class UserCredentials(BaseModel):
    username: str
    password: str


@app.post("/register", status_code=201)
def register(request: Request, data: UserCredentials):
    # 1. Check duplicate first (409 takes priority)
    if _find_user(data.username) is not None:
        raise HTTPException(status_code=409, detail="User already exists")

    # 2. Rate limit: 1 req/min per IP
    client_ip = request.client.host if request.client else "testclient"
    _check_rate_limit(f"register:{client_ip}", max_calls=1)

    fake_users_db[data.username] = pwd_context.hash(data.password)
    return {"message": "New user created"}


@app.post("/login")
def login(request: Request, data: UserCredentials):
    # Rate limit: 5 req/min per IP
    client_ip = request.client.host if request.client else "testclient"
    _check_rate_limit(f"login:{client_ip}", max_calls=5)

    hashed = _find_user(data.username)
    if hashed is None:
        raise HTTPException(status_code=404, detail="User not found")

    if not pwd_context.verify(data.password, hashed):
        raise HTTPException(status_code=401, detail="Authorization failed")

    return {"access_token": _create_token(data.username), "token_type": "bearer"}


@app.get("/protected_resource")
def protected_resource(request: Request):
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")

    token = auth_header.removeprefix("Bearer ").strip()
    payload = _decode_token(token)
    return {"message": "Access granted", "user": payload.get("sub")}
