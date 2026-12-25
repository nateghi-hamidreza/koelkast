import os
from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Path
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pwdlib import PasswordHash
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import create_engine, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models import Project, Task, User

load_dotenv()
SECRET_KEY = os.environ["SECRET_KEY"]
DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql+psycopg://postgres:koelkast@127.0.0.1:5432/koelkast"
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)

password_hash = PasswordHash.recommended()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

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


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        payload = {}
    with Session(engine) as session:
        user = session.get(User, int(payload.get("sub", 0)))
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Please log in",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def check_own_project(session, project_id, user):
    project = session.get(Project, project_id)
    if project is None or project.owner_id != user.id:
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
def list_projects(user: CurrentUser):
    with Session(engine) as session:
        return session.scalars(
            select(Project).where(Project.owner_id == user.id).order_by(Project.id)
        ).all()


@app.post("/projects", status_code=201)
def add_project(new_project: NewProject, user: CurrentUser):
    with Session(engine) as session:
        project = Project(name=new_project.name, owner_id=user.id)
        session.add(project)
        session.commit()
        session.refresh(project)
        return project


@app.get("/projects/{project_id}/tasks")
def list_tasks(project_id: ProjectId, user: CurrentUser):
    with Session(engine) as session:
        check_own_project(session, project_id, user)
        return session.scalars(
            select(Task).where(Task.project_id == project_id).order_by(Task.id)
        ).all()


@app.post("/projects/{project_id}/tasks", status_code=201)
def add_task(project_id: ProjectId, new_task: NewTask, user: CurrentUser):
    with Session(engine) as session:
        check_own_project(session, project_id, user)
        task = Task(project_id=project_id, title=new_task.title)
        session.add(task)
        session.commit()
        session.refresh(task)
        return task


@app.get("/tasks")
def list_all_tasks(user: CurrentUser):
    with Session(engine) as session:
        rows = session.execute(
            select(Task.id, Task.title, Task.done, Project.name.label("project_name"))
            .join(Project)
            .where(Project.owner_id == user.id)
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


@app.post("/login")
def log_in(form: Annotated[OAuth2PasswordRequestForm, Depends()]):
    with Session(engine) as session:
        user = session.scalar(select(User).where(User.email == form.username.lower()))
    if user is None or not password_hash.verify(form.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Wrong email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = jwt.encode(
        {"sub": str(user.id), "exp": datetime.now(UTC) + timedelta(minutes=30)},
        SECRET_KEY,
        algorithm="HS256",
    )
    return {"access_token": token, "token_type": "bearer"}
