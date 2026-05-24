"""
Task 6.3 – Docs protection via MODE env variable.

DEV  → /docs and /openapi.json require Basic Auth (DOCS_USER / DOCS_PASSWORD)
        /redoc is hidden.
PROD → /docs, /openapi.json, /redoc all return 404.

Set environment variables before running:
  MODE=DEV  DOCS_USER=admin  DOCS_PASSWORD=secret  uvicorn task_6_3:app --reload
  MODE=PROD uvicorn task_6_3:app --reload
"""

import os
import secrets

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.openapi.utils import get_openapi
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials

load_dotenv()

MODE = os.getenv("MODE", "DEV").upper()
if MODE not in ("DEV", "PROD"):
    raise ValueError(f"Invalid MODE='{MODE}'. Allowed values: DEV, PROD")

DOCS_USER = os.getenv("DOCS_USER", "admin")
DOCS_PASSWORD = os.getenv("DOCS_PASSWORD", "secret")

# Disable built-in docs so we can control them manually
app = FastAPI(
    title="Task 6.3 – Docs by Mode",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

security = HTTPBasic()


def verify_docs_auth(credentials: HTTPBasicCredentials = Depends(security)):
    user_ok = secrets.compare_digest(credentials.username.encode(), DOCS_USER.encode())
    pass_ok = secrets.compare_digest(credentials.password.encode(), DOCS_PASSWORD.encode())
    if not (user_ok and pass_ok):
        raise HTTPException(
            status_code=401,
            detail="Unauthorized",
            headers={"WWW-Authenticate": "Basic"},
        )


# ── DEV mode: protected /docs and /openapi.json ──────────────────────────────
if MODE == "DEV":

    @app.get("/docs", include_in_schema=False)
    def custom_docs(credentials: HTTPBasicCredentials = Depends(verify_docs_auth)):
        return get_swagger_ui_html(openapi_url="/openapi.json", title="API Docs")

    @app.get("/openapi.json", include_in_schema=False)
    def custom_openapi(credentials: HTTPBasicCredentials = Depends(verify_docs_auth)):
        return get_openapi(title=app.title, version="1.0.0", routes=app.routes)

# ── PROD mode: 404 for all doc endpoints ────────────────────────────────────
else:

    @app.get("/docs", include_in_schema=False)
    @app.get("/redoc", include_in_schema=False)
    @app.get("/openapi.json", include_in_schema=False)
    def docs_not_found():
        raise HTTPException(status_code=404, detail="Not Found")


# ── Normal API routes ────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {"mode": MODE, "message": "App is running"}


@app.get("/health")
def health():
    return {"status": "ok"}
