import secrets
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBasic, HTTPBasicCredentials

app = FastAPI(title="Task 6.1 – Basic Auth")

security = HTTPBasic()

# Simple in-memory users store
FAKE_USERS = {
    "admin": "secret123",
    "user1": "password1",
}


def verify_credentials(credentials: HTTPBasicCredentials = Depends(security)):
    user_password = FAKE_USERS.get(credentials.username)

    # Use secrets.compare_digest to prevent timing attacks
    username_ok = secrets.compare_digest(
        credentials.username.encode(), credentials.username.encode()
    )
    password_ok = (
        user_password is not None
        and secrets.compare_digest(credentials.password.encode(), user_password.encode())
    )

    if not (username_ok and password_ok and user_password is not None):
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username


@app.get("/login")
def login(username: str = Depends(verify_credentials)):
    return {"message": "You got my secret, welcome"}
