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
