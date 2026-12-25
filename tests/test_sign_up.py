ANNA = {"email": "anna@example.com", "password": "anna-password"}


def test_sign_up(client):
    response = client.post("/users", json=ANNA)

    assert response.status_code == 201
    assert response.json() == {"id": 1, "email": "anna@example.com"}


def test_same_email_twice(client):
    client.post("/users", json=ANNA)

    response = client.post("/users", json={**ANNA, "email": "ANNA@example.com"})

    assert response.status_code == 409


def test_short_password(client):
    response = client.post("/users", json={**ANNA, "password": "short"})

    assert response.status_code == 422
