from app.core.security import verify_password
from app.models.user import User


def register_user(client, email="rahul@example.com"):
    return client.post(
        "/users",
        json={
            "name": "Rahul",
            "email": email,
            "department": "Engineering",
            "password": "Learning123",
        },
    )


def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_create_user(client):
    response = register_user(client)

    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["name"] == "Rahul"
    assert data["email"] == "rahul@example.com"
    assert data["department"] == "Engineering"
    assert data["role"] == "EMPLOYEE"
    assert "created_at" in data
    assert "password" not in data
    assert "password_hash" not in data

    with client.app.state.session_factory() as db:
        stored_user = db.query(User).filter_by(email="rahul@example.com").one()

    assert stored_user.password_hash != "Learning123"
    assert verify_password("Learning123", stored_user.password_hash)


def test_signup_cannot_choose_role(client):
    response = client.post(
        "/users",
        json={
            "name": "Rahul",
            "email": "rahul@example.com",
            "password": "Learning123",
            "role": "ADMIN",
        },
    )

    assert response.status_code == 422


def test_get_users_requires_admin(client, create_account):
    employee = create_account(role="EMPLOYEE")
    assert client.get("/users").status_code == 401

    response = client.get("/users", headers=employee["headers"])
    assert response.status_code == 403


def test_admin_can_list_users(client, create_account):
    admin = create_account(role="ADMIN")
    create_account(role="EMPLOYEE")

    response = client.get("/users", headers=admin["headers"])

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_employee_can_get_self_but_not_another_user(client, create_account):
    employee = create_account(role="EMPLOYEE")
    other_employee = create_account(role="EMPLOYEE")

    response = client.get(
        f"/users/{employee['id']}",
        headers=employee["headers"],
    )
    assert response.status_code == 200

    response = client.get(
        f"/users/{other_employee['id']}",
        headers=employee["headers"],
    )
    assert response.status_code == 403


def test_manager_can_get_same_department_user_only(client, create_account):
    manager = create_account(role="MANAGER", department="Engineering")
    same_department = create_account(role="EMPLOYEE", department="Engineering")
    other_department = create_account(role="EMPLOYEE", department="Finance")

    response = client.get(
        f"/users/{same_department['id']}",
        headers=manager["headers"],
    )
    assert response.status_code == 200

    response = client.get(
        f"/users/{other_department['id']}",
        headers=manager["headers"],
    )
    assert response.status_code == 403


def test_get_missing_user(client, create_account):
    employee = create_account(role="EMPLOYEE")

    response = client.get("/users/999", headers=employee["headers"])

    assert response.status_code == 404


def test_admin_can_update_user(client, create_account):
    admin = create_account(role="ADMIN")
    employee = create_account(role="EMPLOYEE")

    response = client.put(
        f"/users/{employee['id']}",
        headers=admin["headers"],
        json={
            "name": "Rahul Sharma",
            "email": employee["email"],
            "department": "Finance",
        },
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Rahul Sharma"
    assert response.json()["department"] == "Finance"


def test_employee_can_update_own_name_and_email(client, create_account):
    employee = create_account(role="EMPLOYEE")

    response = client.put(
        f"/users/{employee['id']}",
        headers=employee["headers"],
        json={"name": "Updated Name", "email": employee["email"]},
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Name"


def test_employee_cannot_change_department(client, create_account):
    employee = create_account(role="EMPLOYEE")

    response = client.put(
        f"/users/{employee['id']}",
        headers=employee["headers"],
        json={
            "name": "Test User",
            "email": employee["email"],
            "department": "Finance",
        },
    )

    assert response.status_code == 403


def test_manager_cannot_update_user(client, create_account):
    manager = create_account(role="MANAGER")
    employee = create_account(role="EMPLOYEE")

    response = client.put(
        f"/users/{employee['id']}",
        headers=manager["headers"],
        json={"name": "Updated Name", "email": employee["email"]},
    )

    assert response.status_code == 403


def test_update_missing_user(client, create_account):
    admin = create_account(role="ADMIN")

    response = client.put(
        "/users/999",
        headers=admin["headers"],
        json={"name": "Rahul", "email": "rahul@example.com"},
    )

    assert response.status_code == 404


def test_duplicate_email_is_rejected(client):
    first = register_user(client)
    second = register_user(client, email="other@example.com")

    assert first.status_code == 201
    assert second.status_code == 201

    duplicate = client.post(
        "/users",
        json={
            "name": "Duplicate",
            "email": "rahul@example.com",
            "password": "Learning123",
        },
    )
    assert duplicate.status_code == 409


def test_invalid_email_is_rejected(client):
    response = client.post(
        "/users",
        json={
            "name": "Rahul",
            "email": "not-an-email",
            "password": "Learning123",
        },
    )

    assert response.status_code == 422


def test_delete_user_is_admin_only(client, create_account):
    employee = create_account(role="EMPLOYEE")
    admin = create_account(role="ADMIN")

    assert client.delete(f"/users/{employee['id']}").status_code == 401
    response = client.delete(
        f"/users/{employee['id']}",
        headers=employee["headers"],
    )
    assert response.status_code == 403

    response = client.delete(
        f"/users/{employee['id']}",
        headers=admin["headers"],
    )
    assert response.status_code == 204
    assert client.get(
        f"/users/{employee['id']}",
        headers=admin["headers"],
    ).status_code == 404


def test_cannot_delete_user_with_assigned_tasks(client, create_account):
    admin = create_account(role="ADMIN")
    employee = create_account(role="EMPLOYEE")

    task_response = client.post(
        "/tasks",
        headers=admin["headers"],
        json={"title": "Write API tests", "assigned_to": employee["id"]},
    )
    assert task_response.status_code == 201

    response = client.delete(
        f"/users/{employee['id']}",
        headers=admin["headers"],
    )

    assert response.status_code == 409
