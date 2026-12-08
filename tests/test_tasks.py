import pytest


def test_tasks_crud_and_assignments(api, project, user, user_data):
    second = api.post("/users", json={**user_data, "email": "second@example.com"}).json()
    data = {"title": "Задача", "project_id": project["id"], "assignee_ids": [second["id"], user["id"]]}
    response = api.post("/tasks", json=data)
    assert response.status_code == 201
    task = response.json()
    path = f"/tasks/{task['id']}"
    assert task["assignees"] == [user, second]
    assert api.get(path).json() == task
    updated = api.put(path, json={**data, "status": "in_progress", "assignee_ids": [second["id"]]})
    assert updated.status_code == 200
    assert updated.json()["assignees"] == [second]
    assert api.delete(f"/users/{second['id']}").status_code == 204
    assert api.get(path).json()["assignees"] == []
    assert api.delete(path).status_code == 204
    assert api.get(path).status_code == 404
    assert api.put(path, json=data).status_code == 404
    assert api.delete(path).status_code == 404


def test_filter_before_pagination_and_cascade(api, project):
    for status in ("done", "todo", "done"):
        assert api.post("/tasks", json={
            "title": status, "status": status, "project_id": project["id"]
        }).status_code == 201
    response = api.get("/tasks", params={"status": "done", "page": 2, "size": 1})
    assert response.status_code == 200
    assert [task["id"] for task in response.json()] == [3]
    assert api.get("/tasks", params={"page": 9, "size": 1}).json() == []
    assert api.delete(f"/projects/{project['id']}").status_code == 204
    assert api.get("/tasks").json() == []


@pytest.mark.parametrize("query", [{"status": "unknown"}, {"page": 0}, {"size": 101}])
def test_invalid_query(api, query):
    assert api.get("/tasks", params=query).status_code == 422


def test_invalid_task(api, project):
    data = {"title": "Задача", "project_id": project["id"]}
    assert api.post("/tasks", json={**data, "project_id": 999}).status_code == 404
    assert api.post("/tasks", json={**data, "assignee_ids": [999]}).status_code == 404
    assert api.post("/tasks", json={**data, "status": "unknown"}).status_code == 422
    created = api.post("/tasks", json=data).json()
    assert api.put(f"/tasks/{created['id']}", json={}).status_code == 422
