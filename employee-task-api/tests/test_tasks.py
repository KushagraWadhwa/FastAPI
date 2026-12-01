def create_task(client, headers, title="Build API", **fields):
    return client.post(
        "/tasks",
        headers=headers,
        json={"title": title, **fields},
    )


def test_create_task_requires_admin_or_manager(client, create_account):
    employee = create_account(role="EMPLOYEE")

    assert client.post("/tasks", json={"title": "Build API"}).status_code == 401
    response = create_task(client, employee["headers"])

    assert response.status_code == 403


def test_admin_can_create_task_assigned_to_user(client, create_account):
    admin = create_account(role="ADMIN")
    employee = create_account(role="EMPLOYEE")

    response = create_task(
        client,
        admin["headers"],
        assigned_to=employee["id"],
    )

    assert response.status_code == 201
    assert response.json()["assigned_to"] == employee["id"]


def test_manager_can_assign_task_within_department(client, create_account):
    manager = create_account(role="MANAGER", department="Engineering")
    employee = create_account(role="EMPLOYEE", department="Engineering")

    response = create_task(
        client,
        manager["headers"],
        assigned_to=employee["id"],
    )

    assert response.status_code == 201


def test_manager_cannot_assign_task_outside_department(client, create_account):
    manager = create_account(role="MANAGER", department="Engineering")
    employee = create_account(role="EMPLOYEE", department="Finance")

    response = create_task(
        client,
        manager["headers"],
        assigned_to=employee["id"],
    )

    assert response.status_code == 403


def test_cannot_assign_task_to_missing_user(client, create_account):
    admin = create_account(role="ADMIN")

    response = create_task(client, admin["headers"], assigned_to=999)

    assert response.status_code == 404


def test_admin_manager_and_employee_task_lists_are_scoped(client, create_account):
    admin = create_account(role="ADMIN")
    manager = create_account(role="MANAGER", department="Engineering")
    engineering_employee = create_account(role="EMPLOYEE", department="Engineering")
    finance_employee = create_account(role="EMPLOYEE", department="Finance")

    engineering_task = create_task(
        client,
        admin["headers"],
        title="Engineering task",
        assigned_to=engineering_employee["id"],
    ).json()
    create_task(
        client,
        admin["headers"],
        title="Finance task",
        assigned_to=finance_employee["id"],
    )
    create_task(client, admin["headers"], title="Unassigned task")

    assert client.get("/tasks").status_code == 401

    admin_response = client.get("/tasks", headers=admin["headers"])
    manager_response = client.get("/tasks", headers=manager["headers"])
    employee_response = client.get(
        "/tasks",
        headers=engineering_employee["headers"],
    )

    assert admin_response.status_code == 200
    assert len(admin_response.json()) == 3
    assert manager_response.status_code == 200
    assert [task["id"] for task in manager_response.json()] == [
        engineering_task["id"]
    ]
    assert employee_response.status_code == 200
    assert [task["id"] for task in employee_response.json()] == [
        engineering_task["id"]
    ]


def test_task_detail_is_scoped_to_owner_or_department(client, create_account):
    admin = create_account(role="ADMIN")
    manager = create_account(role="MANAGER", department="Engineering")
    employee = create_account(role="EMPLOYEE", department="Engineering")
    other_employee = create_account(role="EMPLOYEE", department="Finance")

    task = create_task(
        client,
        admin["headers"],
        assigned_to=employee["id"],
    ).json()

    assert client.get(f"/tasks/{task['id']}").status_code == 401
    assert client.get(
        f"/tasks/{task['id']}",
        headers=employee["headers"],
    ).status_code == 200
    assert client.get(
        f"/tasks/{task['id']}",
        headers=other_employee["headers"],
    ).status_code == 403
    assert client.get(
        f"/tasks/{task['id']}",
        headers=manager["headers"],
    ).status_code == 200


def test_employee_can_update_only_own_task_status(client, create_account):
    admin = create_account(role="ADMIN")
    employee = create_account(role="EMPLOYEE")
    other_employee = create_account(role="EMPLOYEE")
    task = create_task(
        client,
        admin["headers"],
        assigned_to=employee["id"],
    ).json()

    response = client.patch(
        f"/tasks/{task['id']}",
        headers=employee["headers"],
        json={"status": "completed"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "completed"

    response = client.patch(
        f"/tasks/{task['id']}",
        headers=employee["headers"],
        json={"title": "Changed title"},
    )
    assert response.status_code == 403

    response = client.patch(
        f"/tasks/{task['id']}",
        headers=other_employee["headers"],
        json={"status": "completed"},
    )
    assert response.status_code == 403


def test_admin_can_update_task(client, create_account):
    admin = create_account(role="ADMIN")
    task = create_task(client, admin["headers"]).json()

    response = client.put(
        f"/tasks/{task['id']}",
        headers=admin["headers"],
        json={"title": "Updated title"},
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated title"


def test_patch_missing_task(client, create_account):
    admin = create_account(role="ADMIN")

    response = client.patch(
        "/tasks/999",
        headers=admin["headers"],
        json={"status": "completed"},
    )

    assert response.status_code == 404


def test_invalid_task_status(client, create_account):
    admin = create_account(role="ADMIN")

    response = client.post(
        "/tasks",
        headers=admin["headers"],
        json={"title": "Build API", "status": "unknown"},
    )

    assert response.status_code == 422


def test_delete_task_is_admin_only(client, create_account):
    admin = create_account(role="ADMIN")
    employee = create_account(role="EMPLOYEE")
    task = create_task(client, admin["headers"]).json()

    assert client.delete(f"/tasks/{task['id']}").status_code == 401
    response = client.delete(
        f"/tasks/{task['id']}",
        headers=employee["headers"],
    )
    assert response.status_code == 403

    response = client.delete(
        f"/tasks/{task['id']}",
        headers=admin["headers"],
    )
    assert response.status_code == 204


def test_manager_without_department_sees_no_tasks(client, create_account):
    admin = create_account(role="ADMIN")
    manager = create_account(role="MANAGER", department=None)
    create_task(client, admin["headers"])

    response = client.get("/tasks", headers=manager["headers"])

    assert response.status_code == 200
    assert response.json() == []
