def test_app_is_healthy(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_database_is_healthy(client):
    response = client.get("/health/database")

    assert response.status_code == 200
