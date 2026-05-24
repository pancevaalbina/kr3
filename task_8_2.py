"""
Task 8.2 – CRUD Todo API backed by SQLite.

POST   /todos        → create
GET    /todos/{id}   → read one
PUT    /todos/{id}   → update
DELETE /todos/{id}   → delete
GET    /todos        → list all (bonus)
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

from database import get_db_connection, init_db

app = FastAPI(title="Task 8.2 – CRUD Todos")


@app.on_event("startup")
def startup():
    init_db()


# ── Pydantic models ──────────────────────────────────────────────────────────

class TodoCreate(BaseModel):
    title: str
    description: str


class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


class TodoOut(BaseModel):
    id: int
    title: str
    description: str
    completed: bool


# ── Helpers ──────────────────────────────────────────────────────────────────

def _row_to_dict(row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "completed": bool(row["completed"]),
    }


def _get_or_404(todo_id: int, conn):
    row = conn.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Todo with id={todo_id} not found")
    return row


# ── Routes ───────────────────────────────────────────────────────────────────

@app.post("/todos", status_code=201, response_model=TodoOut)
def create_todo(todo: TodoCreate):
    conn = get_db_connection()
    cursor = conn.execute(
        "INSERT INTO todos (title, description, completed) VALUES (?, ?, 0)",
        (todo.title, todo.description),
    )
    conn.commit()
    new_id = cursor.lastrowid
    row = conn.execute("SELECT * FROM todos WHERE id = ?", (new_id,)).fetchone()
    conn.close()
    return _row_to_dict(row)


@app.get("/todos/{todo_id}", response_model=TodoOut)
def get_todo(todo_id: int):
    conn = get_db_connection()
    row = _get_or_404(todo_id, conn)
    result = _row_to_dict(row)
    conn.close()
    return result


@app.put("/todos/{todo_id}", response_model=TodoOut)
def update_todo(todo_id: int, payload: TodoUpdate):
    conn = get_db_connection()
    row = _get_or_404(todo_id, conn)

    updated = _row_to_dict(row)
    if payload.title is not None:
        updated["title"] = payload.title
    if payload.description is not None:
        updated["description"] = payload.description
    if payload.completed is not None:
        updated["completed"] = payload.completed

    conn.execute(
        "UPDATE todos SET title=?, description=?, completed=? WHERE id=?",
        (updated["title"], updated["description"], int(updated["completed"]), todo_id),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
    result = _row_to_dict(row)
    conn.close()
    return result


@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int):
    conn = get_db_connection()
    _get_or_404(todo_id, conn)
    conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    conn.commit()
    conn.close()
    return {"message": f"Todo {todo_id} deleted successfully"}


@app.get("/todos", response_model=list[TodoOut])
def list_todos():
    conn = get_db_connection()
    rows = conn.execute("SELECT * FROM todos ORDER BY id").fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]
