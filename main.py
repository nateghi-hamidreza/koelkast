import psycopg
from fastapi import FastAPI, HTTPException
from psycopg.rows import dict_row
from pydantic import BaseModel, Field

DATABASE_URL = "postgresql://postgres:koelkast@127.0.0.1:5432/koelkast"

app = FastAPI()


class NewProject(BaseModel):
    name: str = Field(min_length=1)


class NewTask(BaseModel):
    title: str = Field(min_length=1)


def connect():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def check_project_exists(connection, project_id):
    project = connection.execute(
        "SELECT id FROM projects WHERE id = %s", (project_id,)
    ).fetchone()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")


@app.get("/health")
def check_health():
    return {"status": "ok"}


@app.get("/health/database")
def check_database():
    with connect() as connection:
        connection.execute("SELECT 1")
    return {"status": "ok"}


@app.get("/projects")
def list_projects():
    with connect() as connection:
        return connection.execute("SELECT id, name FROM projects ORDER BY id").fetchall()


@app.post("/projects", status_code=201)
def add_project(new_project: NewProject):
    with connect() as connection:
        return connection.execute(
            "INSERT INTO projects (name) VALUES (%s) RETURNING id, name",
            (new_project.name,),
        ).fetchone()


@app.get("/projects/{project_id}/tasks")
def list_tasks(project_id: int):
    with connect() as connection:
        check_project_exists(connection, project_id)
        return connection.execute(
            "SELECT id, project_id, title FROM tasks WHERE project_id = %s ORDER BY id",
            (project_id,),
        ).fetchall()


@app.post("/projects/{project_id}/tasks", status_code=201)
def add_task(project_id: int, new_task: NewTask):
    with connect() as connection:
        check_project_exists(connection, project_id)
        return connection.execute(
            "INSERT INTO tasks (project_id, title) VALUES (%s, %s) RETURNING id, project_id, title",
            (project_id, new_task.title),
        ).fetchone()


@app.get("/tasks")
def list_all_tasks():
    with connect() as connection:
        return connection.execute("""
            SELECT tasks.id, tasks.title, projects.name AS project_name
            FROM tasks
            JOIN projects ON projects.id = tasks.project_id
            ORDER BY tasks.id
        """).fetchall()
