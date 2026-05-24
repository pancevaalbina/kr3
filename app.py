"""
Контрольная работа №3 – FastAPI
================================
Все задания подключены как отдельные роутеры:

  /task61  → Задание 6.1  (GET /login)              – Basic Auth
  /task62  → Задание 6.2  (POST /register, GET /login) – Hashed passwords
  /task63  → Задание 6.3  (GET /docs protected)     – MODE=DEV/PROD
  /task64  → Задание 6.4  (POST /login, GET /protected_resource) – JWT
  /task65  → Задание 6.5  (POST /register, POST /login, rate limiting) – JWT + SlowAPI
  /task71  → Задание 7.1  (RBAC + JWT)
  /task81  → Задание 8.1  (POST /register → SQLite)
  /task82  → Задание 8.2  (CRUD /todos → SQLite)

Swagger UI: http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI

import task_6_1
import task_6_2
import task_6_3
import task_6_4
import task_6_5
import task_7_1
import task_8_1
import task_8_2
from database import init_db

app = FastAPI(
    title="КР №3 – Технологии разработки серверных приложений",
    description=__doc__,
    version="1.0.0",
)


@app.on_event("startup")
def startup():
    init_db()


app.mount("/task61", task_6_1.app)
app.mount("/task62", task_6_2.app)
app.mount("/task63", task_6_3.app)
app.mount("/task64", task_6_4.app)
app.mount("/task65", task_6_5.app)
app.mount("/task71", task_7_1.app)
app.mount("/task81", task_8_1.app)
app.mount("/task82", task_8_2.app)


@app.get("/", tags=["root"])
def root():
    return {
        "message": "Контрольная работа №3",
        "docs": "/docs",
        "tasks": {
            "6.1": "/task61/docs",
            "6.2": "/task62/docs",
            "6.3": "/task63/docs",
            "6.4": "/task64/docs",
            "6.5": "/task65/docs",
            "7.1": "/task71/docs",
            "8.1": "/task81/docs",
            "8.2": "/task82/docs",
        },
    }
