from datetime import UTC, datetime, timedelta

import jwt

from main import SECRET_KEY


def make_token(minutes, key):
    expires = datetime.now(UTC) + timedelta(minutes=minutes)
    token = jwt.encode({"sub": "1", "exp": expires}, key, algorithm="HS256")
    return {"Authorization": f"Bearer {token}"}


def test_token_works(client, anna):
    response = client.get("/projects", headers=anna)

    assert response.status_code == 200


def test_wrong_password(client, anna):
    response = client.post(
        "/login", data={"username": "anna@example.com", "password": "wrong-password"}
    )

    assert response.status_code == 401


def test_unknown_email(client):
    response = client.post(
        "/login", data={"username": "nobody@example.com", "password": "a-good-password"}
    )

    assert response.status_code == 401


def test_expired_token(client, anna):
    response = client.get("/projects", headers=make_token(minutes=-1, key=SECRET_KEY))

    assert response.status_code == 401


def test_fake_token(client, anna):
    fake_key = "a-key-that-a-thief-made-up-at-home"

    response = client.get("/projects", headers=make_token(minutes=30, key=fake_key))

    assert response.status_code == 401
