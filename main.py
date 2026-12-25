import psycopg
from fastapi import FastAPI

DATABASE_URL = "postgresql://postgres:koelkast@127.0.0.1:5432/koelkast"

app = FastAPI()


def connect():
    return psycopg.connect(DATABASE_URL)


@app.get("/health")
def check_health():
    return {"status": "ok"}


@app.get("/health/database")
def check_database():
    with connect() as connection:
        connection.execute("SELECT 1")
    return {"status": "ok"}
