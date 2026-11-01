def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_create_user(client):
    response = client.post(
        "/users",
        json={
            "name": "Rahul",
            "email": "rahul@example.com",
            "department": "Engineering",
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["id"] == 1
    assert data["name"] == "Rahul"
    assert data["email"] == "rahul@example.com"
    assert data["department"] == "Engineering"
    assert "created_at" in data


def test_get_users(client):
    client.post(
        "/users",
        json={
            "name": "Rahul",
            "email": "rahul@example.com",
        },
    )

    response = client.get("/users")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_user_by_id(client):
    created = client.post(
        "/users",
        json={
            "name": "Rahul",
            "email": "rahul@example.com",
        },
    )

    user_id = created.json()["id"]

    response = client.get(f"/users/{user_id}")

    assert response.status_code == 200
    assert response.json()["name"] == "Rahul"


def test_get_missing_user(client):
    response = client.get("/users/999")

    assert response.status_code == 404


def test_update_user(client):
    created = client.post(
        "/users",
        json={
            "name": "Rahul",
            "email": "rahul@example.com",
            "department": "Engineering",
        },
    )

    user_id = created.json()["id"]

    response = client.put(
        f"/users/{user_id}",
        json={
            "name": "Rahul Sharma",
            "email": "rahul@example.com",
            "department": "Finance",
        },
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Rahul Sharma"
    assert response.json()["department"] == "Finance"


def test_update_missing_user(client):
    response = client.put(
        "/users/999",
        json={
            "name": "Rahul",
            "email": "rahul@example.com",
        },
    )

    assert response.status_code == 404


def test_duplicate_email_is_rejected(client):
    payload = {
        "name": "Rahul",
        "email": "rahul@example.com",
    }

    first = client.post("/users", json=payload)
    second = client.post("/users", json=payload)

    assert first.status_code == 201
    assert second.status_code == 409


def test_invalid_email_is_rejected(client):
    response = client.post(
        "/users",
        json={
            "name": "Rahul",
            "email": "not-an-email",
        },
    )

    assert response.status_code == 422


def test_delete_user(client):
    created = client.post(
        "/users",
        json={
            "name": "Rahul",
            "email": "rahul@example.com",
        },
    )

    user_id = created.json()["id"]

    response = client.delete(f"/users/{user_id}")

    assert response.status_code == 204
    assert client.get(f"/users/{user_id}").status_code == 404


def test_cannot_delete_user_with_assigned_tasks(client):
    user = client.post(
        "/users",
        json={
            "name": "Rahul",
            "email": "rahul@example.com",
        },
    ).json()

    client.post(
        "/tasks",
        json={
            "title": "Write API tests",
            "assigned_to": user["id"],
        },
    )

    response = client.delete(f"/users/{user['id']}")

    assert response.status_code == 409