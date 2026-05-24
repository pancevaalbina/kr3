"""
Task 8.1 – SQLite /register endpoint (raw SQL, no SQLAlchemy).

POST /register   → save username + password to SQLite users table
GET  /users      → list all registered users (for debugging)
"""

from fastapi import FastAPI
from pydantic import BaseModel

from database import get_db_connection, init_db

app = FastAPI(title="Task 8.1 – SQLite Register")


@app.on_event("startup")
def startup():
    init_db()


# ── Pydantic model ───────────────────────────────────────────────────────────

class User(BaseModel):
    username: str
    password: str


# ── Routes ───────────────────────────────────────────────────────────────────

@app.post("/register")
def register(user: User):
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO users (username, password) VALUES (?, ?)",
        (user.username, user.password),
    )
    conn.commit()
    conn.close()
    return {"message": "User registered successfully!"}


@app.get("/users")
def list_users():
    """Dev helper – list all users in the DB."""
    conn = get_db_connection()
    rows = conn.execute("SELECT id, username FROM users").fetchall()
    conn.close()
    return [{"id": r["id"], "username": r["username"]} for r in rows]
