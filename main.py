from typing import Annotated

from fastapi import FastAPI, HTTPException, Path
from pwdlib import PasswordHash
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import create_engine, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models import Project, Task, User

DATABASE_URL = "postgresql+psycopg://postgres:koelkast@127.0.0.1:5432/koelkast"

engine = create_engine(DATABASE_URL, pool_pre_ping=True)

password_hash = PasswordHash.recommended()

app = FastAPI()

ProjectId = Annotated[int, Path(ge=1, le=2_147_483_647)]


class NewProject(BaseModel):
    name: str = Field(min_length=1)


class NewTask(BaseModel):
    title: str = Field(min_length=1)


class NewUser(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=100)


class PublicUser(BaseModel):
    id: int
    email: str


def check_project_exists(session, project_id):
    if session.get(Project, project_id) is None:
        raise HTTPException(status_code=404, detail="Project not found")


@app.get("/health")
def check_health():
    return {"status": "ok"}


@app.get("/health/database")
def check_database():
    with Session(engine) as session:
        session.execute(text("SELECT 1"))
    return {"status": "ok"}


@app.get("/projects")
def list_projects():
    with Session(engine) as session:
        return session.scalars(select(Project).order_by(Project.id)).all()


@app.post("/projects", status_code=201)
def add_project(new_project: NewProject):
    with Session(engine) as session:
        project = Project(name=new_project.name)
        session.add(project)
        session.commit()
        session.refresh(project)
        return project


@app.get("/projects/{project_id}/tasks")
def list_tasks(project_id: ProjectId):
    with Session(engine) as session:
        check_project_exists(session, project_id)
        return session.scalars(
            select(Task).where(Task.project_id == project_id).order_by(Task.id)
        ).all()


@app.post("/projects/{project_id}/tasks", status_code=201)
def add_task(project_id: ProjectId, new_task: NewTask):
    with Session(engine) as session:
        check_project_exists(session, project_id)
        task = Task(project_id=project_id, title=new_task.title)
        session.add(task)
        session.commit()
        session.refresh(task)
        return task


@app.get("/tasks")
def list_all_tasks():
    with Session(engine) as session:
        rows = session.execute(
            select(Task.id, Task.title, Task.done, Project.name.label("project_name"))
            .join(Project)
            .order_by(Task.id)
        ).mappings()
        return [dict(row) for row in rows]


@app.post("/users", status_code=201, response_model=PublicUser)
def sign_up(new_user: NewUser):
    with Session(engine) as session:
        user = User(
            email=new_user.email.lower(),
            hashed_password=password_hash.hash(new_user.password),
        )
        session.add(user)
        try:
            session.commit()
        except IntegrityError:
            raise HTTPException(status_code=409, detail="Email already in use")
        session.refresh(user)
        return user
