def test_project_crud(api, project, user):
    path = f"/projects/{project['id']}"
    assert api.get("/projects").json() == [project]
    assert api.get(path).json() == project
    data = {"title": "Обновлённый", "owner_id": user["id"], "description": "Описание"}
    assert api.put(path, json=data).json() == {"id": project["id"], **data}
    assert api.delete(f"/users/{user['id']}").status_code == 409
    assert api.delete(path).status_code == 204
    assert api.get(path).status_code == 404
    assert api.put(path, json=data).status_code == 404
    assert api.delete(path).status_code == 404


def test_invalid_project(api, user, project):
    assert api.post("/projects", json={"title": "Проект", "owner_id": 999}).status_code == 404
    assert api.post("/projects", json={"title": "  ", "owner_id": user["id"]}).status_code == 422
    assert api.put(f"/projects/{project['id']}", json={}).status_code == 422
