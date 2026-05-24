"""
Task 7.1 – Role-Based Access Control (RBAC) with JWT.

Roles and permissions:
  admin  → create, read, update, delete
  user   → read, update
  guest  → read

Routes:
  POST /register              → register with a role
  POST /login                 → returns JWT with role claim
  GET  /protected_resource    → admin + user only
  POST /admin/resource        → admin only  (create)
  GET  /user/resource         → admin + user (read)
  PUT  /user/resource/{id}    → admin + user (update)
  DELETE /admin/resource/{id} → admin only  (delete)
  GET  /guest/resource        → all roles   (read)
"""

import secrets
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, FastAPI, HTTPException, Request
from passlib.context import CryptContext
from pydantic import BaseModel

app = FastAPI(title="Task 7.1 – RBAC")

SECRET_KEY = "rbac-secret-key-change-in-production"
ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 60
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# In-memory DB: username -> {hashed_password, role}
fake_users_db: dict[str, dict] = {
    # Pre-seeded users for easy testing
    "superadmin": {
        "hashed_password": pwd_context.hash("adminpass"),
        "role": "admin",
    },
    "regularuser": {
        "hashed_password": pwd_context.hash("userpass"),
        "role": "user",
    },
    "visitor": {
        "hashed_password": pwd_context.hash("guestpass"),
        "role": "guest",
    },
}

ROLE_PERMISSIONS: dict[str, set[str]] = {
    "admin": {"create", "read", "update", "delete"},
    "user":  {"read", "update"},
    "guest": {"read"},
}

VALID_ROLES = set(ROLE_PERMISSIONS.keys())


# ── Pydantic models ──────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    username: str
    password: str
    role: str = "guest"


class LoginRequest(BaseModel):
    username: str
    password: str


# ── Helpers ──────────────────────────────────────────────────────────────────

def _find_user(username: str) -> dict | None:
    for stored, data in fake_users_db.items():
        if secrets.compare_digest(stored.encode(), username.encode()):
            return {"username": stored, **data}
    return None


def _create_token(username: str, role: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=TOKEN_EXPIRE_MINUTES)
    return jwt.encode(
        {"sub": username, "role": role, "exp": expire},
        SECRET_KEY, algorithm=ALGORITHM,
    )


def _decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


def _get_current_user(request: Request) -> dict:
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    payload = _decode_token(auth.removeprefix("Bearer ").strip())
    return payload


def _require_permission(permission: str):
    """Dependency factory: raises 403 if role lacks the required permission."""
    def checker(payload: dict = Depends(_get_current_user)):
        role = payload.get("role", "")
        if permission not in ROLE_PERMISSIONS.get(role, set()):
            raise HTTPException(
                status_code=403,
                detail=f"Role '{role}' does not have '{permission}' permission",
            )
        return payload
    return checker


# ── Routes ───────────────────────────────────────────────────────────────────

@app.post("/register", status_code=201)
def register(data: RegisterRequest):
    if data.role not in VALID_ROLES:
        raise HTTPException(status_code=400, detail=f"Invalid role. Choose from: {VALID_ROLES}")
    if _find_user(data.username):
        raise HTTPException(status_code=409, detail="User already exists")

    fake_users_db[data.username] = {
        "hashed_password": pwd_context.hash(data.password),
        "role": data.role,
    }
    return {"message": f"User '{data.username}' registered with role '{data.role}'"}


@app.post("/login")
def login(data: LoginRequest):
    user = _find_user(data.username)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if not pwd_context.verify(data.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Authorization failed")

    token = _create_token(data.username, user["role"])
    return {"access_token": token, "token_type": "bearer", "role": user["role"]}


# Protected resource – admin and user only
@app.get("/protected_resource")
def protected_resource(payload: dict = Depends(_require_permission("read"))):
    return {"message": "Access granted", "user": payload["sub"], "role": payload["role"]}


# Admin-only: create
@app.post("/admin/resource")
def admin_create(payload: dict = Depends(_require_permission("create"))):
    return {"message": "Resource created", "by": payload["sub"]}


# Admin-only: delete
@app.delete("/admin/resource/{resource_id}")
def admin_delete(resource_id: int, payload: dict = Depends(_require_permission("delete"))):
    return {"message": f"Resource {resource_id} deleted", "by": payload["sub"]}


# User + admin: read
@app.get("/user/resource")
def user_read(payload: dict = Depends(_require_permission("read"))):
    return {"message": "Resource data", "role": payload["role"]}


# User + admin: update
@app.put("/user/resource/{resource_id}")
def user_update(resource_id: int, payload: dict = Depends(_require_permission("update"))):
    return {"message": f"Resource {resource_id} updated", "by": payload["sub"]}


# All roles: read
@app.get("/guest/resource")
def guest_read(payload: dict = Depends(_get_current_user)):
    return {"message": "Public resource", "role": payload.get("role")}
