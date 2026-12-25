import os

os.environ["DATABASE_URL"] = "postgresql+psycopg://postgres:koelkast@127.0.0.1:5432/koelkast_test"
os.environ["SECRET_KEY"] = "a-key-that-is-only-used-in-the-tests"

import pytest
from fastapi.testclient import TestClient

from main import app, engine
from models import Base


@pytest.fixture
def client():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    return TestClient(app)


def sign_up_and_log_in(client, email):
    client.post("/users", json={"email": email, "password": "a-good-password"})
    response = client.post("/login", data={"username": email, "password": "a-good-password"})
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def anna(client):
    return sign_up_and_log_in(client, "anna@example.com")


@pytest.fixture
def bob(client):
    return sign_up_and_log_in(client, "bob@example.com")
