def create_user(client):
    response = client.post(
        "/users",
        json={
            "name": "Rahul",
            "email": "rahul@example.com",
        },
    )

    assert response.status_code == 201
    return response.json()


def test_create_task(client):
    response = client.post(
        "/tasks",
        json={
            "title": "Build API",
            "description": "Implement the backend",
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Build API"
    assert data["status"] == "pending"
    assert data["assigned_to"] is None


def test_create_task_assigned_to_user(client):
    user = create_user(client)

    response = client.post(
        "/tasks",
        json={
            "title": "Build API",
            "assigned_to": user["id"],
        },
    )

    assert response.status_code == 201
    assert response.json()["assigned_to"] == user["id"]


def test_cannot_assign_task_to_missing_user(client):
    response = client.post(
        "/tasks",
        json={
            "title": "Build API",
            "assigned_to": 999,
        },
    )

    assert response.status_code == 404


def test_get_tasks(client):
    client.post("/tasks", json={"title": "Task 1"})
    client.post("/tasks", json={"title": "Task 2"})

    response = client.get("/tasks")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_patch_task_status_preserves_other_fields(client):
    created = client.post(
        "/tasks",
        json={
            "title": "Build API",
            "description": "Initial description",
        },
    ).json()

    task_id = created["id"]

    response = client.patch(
        f"/tasks/{task_id}",
        json={"status": "completed"},
    )

    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "completed"
    assert data["title"] == "Build API"
    assert data["description"] == "Initial description"


def test_patch_can_unassign_task(client):
    user = create_user(client)

    task = client.post(
        "/tasks",
        json={
            "title": "Build API",
            "assigned_to": user["id"],
        },
    ).json()

    response = client.patch(
        f"/tasks/{task['id']}",
        json={"assigned_to": None},
    )

    assert response.status_code == 200
    assert response.json()["assigned_to"] is None


def test_patch_missing_task(client):
    response = client.patch(
        "/tasks/999",
        json={"status": "completed"},
    )

    assert response.status_code == 404


def test_invalid_task_status(client):
    response = client.post(
        "/tasks",
        json={
            "title": "Build API",
            "status": "unknown",
        },
    )

    assert response.status_code == 422


def test_delete_task(client):
    task = client.post(
        "/tasks",
        json={"title": "Build API"},
    ).json()

    response = client.delete(f"/tasks/{task['id']}")

    assert response.status_code == 204

    tasks = client.get("/tasks").json()
    assert all(item["id"] != task["id"] for item in tasks)