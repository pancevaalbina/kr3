import secrets
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from passlib.context import CryptContext
from pydantic import BaseModel

app = FastAPI(title="Task 6.2 – Hashed Passwords")

security = HTTPBasic()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# In-memory DB: username -> UserInDB
fake_users_db: dict = {}


# ── Pydantic models ──────────────────────────────────────────────────────────

class UserBase(BaseModel):
    username: str


class User(UserBase):
    password: str


class UserInDB(UserBase):
    hashed_password: str


# ── Auth dependency ──────────────────────────────────────────────────────────

def auth_user(credentials: HTTPBasicCredentials = Depends(security)) -> UserInDB:
    # Find user with timing-safe compare
    found_user: UserInDB | None = None
    for stored_username, user in fake_users_db.items():
        if secrets.compare_digest(stored_username.encode(), credentials.username.encode()):
            found_user = user
            break

    if found_user is None or not pwd_context.verify(
        credentials.password, found_user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    return found_user


# ── Routes ───────────────────────────────────────────────────────────────────

@app.post("/register", status_code=201)
def register(user: User):
    if user.username in fake_users_db:
        raise HTTPException(status_code=409, detail="User already exists")

    hashed = pwd_context.hash(user.password)
    fake_users_db[user.username] = UserInDB(
        username=user.username,
        hashed_password=hashed,
    )
    return {"message": f"User '{user.username}' registered successfully"}


@app.get("/login")
def login(current_user: UserInDB = Depends(auth_user)):
    return {"message": f"Welcome, {current_user.username}!"}
