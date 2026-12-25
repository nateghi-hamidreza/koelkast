import pytest


@pytest.fixture
def kitchen(client, anna):
    project = client.post("/projects", json={"name": "Kitchen"}, headers=anna).json()
    client.post(f"/projects/{project['id']}/tasks", json={"title": "Buy milk"}, headers=anna)
    return project


@pytest.mark.parametrize("path", ["/projects", "/projects/1/tasks", "/tasks"])
def test_reading_needs_a_token(client, path):
    assert client.get(path).status_code == 401


@pytest.mark.parametrize("path", ["/projects", "/projects/1/tasks"])
def test_adding_needs_a_token(client, path):
    assert client.post(path, json={"name": "x", "title": "x"}).status_code == 401


def test_anna_sees_her_own_data(client, anna, kitchen):
    projects = client.get("/projects", headers=anna).json()
    project_tasks = client.get(f"/projects/{kitchen['id']}/tasks", headers=anna).json()
    all_tasks = client.get("/tasks", headers=anna).json()

    assert [project["name"] for project in projects] == ["Kitchen"]
    assert [task["title"] for task in project_tasks] == ["Buy milk"]
    assert [task["project_name"] for task in all_tasks] == ["Kitchen"]


def test_bob_sees_nothing_of_anna(client, bob, kitchen):
    assert client.get("/projects", headers=bob).json() == []
    assert client.get("/tasks", headers=bob).json() == []


def test_bob_cannot_open_annas_project(client, bob, kitchen):
    response = client.get(f"/projects/{kitchen['id']}/tasks", headers=bob)

    assert response.status_code == 404


def test_bob_cannot_add_to_annas_project(client, anna, bob, kitchen):
    path = f"/projects/{kitchen['id']}/tasks"

    response = client.post(path, json={"title": "Eat everything"}, headers=bob)

    assert response.status_code == 404
    assert len(client.get(path, headers=anna).json()) == 1
