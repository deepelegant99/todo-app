from contextlib import closing
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from database import get_connection, init_db

from pathlib import Path
from fastapi.responses import FileResponse

app = FastAPI()

init_db()


class Task(BaseModel):
    title: str
    completed: bool = False


@app.get("/tasks")
def get_tasks():
    with closing(get_connection()) as conn:
        rows = conn.execute(
            "SELECT * FROM tasks ORDER BY id"
        ).fetchall()

        return [
            {
                "id": row["id"],
                "title": row["title"],
                "completed": bool(row["completed"])
            }
            for row in rows
        ]


@app.post("/tasks")
def create_task(task: Task):
    with closing(get_connection()) as conn:
        cursor = conn.execute(
            "INSERT INTO tasks (title, completed) VALUES (?, ?)",
            (task.title, task.completed)
        )
        conn.commit()

        return {"id": cursor.lastrowid, **task.model_dump()}


@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: Task):
    with closing(get_connection()) as conn:
        cursor = conn.execute(
            "UPDATE tasks SET title = ?, completed = ? WHERE id = ?",
            (task.title, task.completed, task_id)
        )

        if cursor.rowcount == 0:
            raise HTTPException(404, "Task not found")

        conn.commit()

        return {"id": task_id, **task.model_dump()}


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    with closing(get_connection()) as conn:
        cursor = conn.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,)
        )

        if cursor.rowcount == 0:
            raise HTTPException(404, "Task not found")

        conn.commit()

        return {"message": "Task deleted"}

@app.get("/")
def home():
    return FileResponse(
        Path(__file__).parent / "index.html"
    )