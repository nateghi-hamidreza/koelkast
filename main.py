import psycopg
from fastapi import FastAPI
from psycopg.rows import dict_row
from pydantic import BaseModel, Field

DATABASE_URL = "postgresql://postgres:koelkast@127.0.0.1:5432/koelkast"

app = FastAPI()


class NewProject(BaseModel):
    name: str = Field(min_length=1)


def connect():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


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
