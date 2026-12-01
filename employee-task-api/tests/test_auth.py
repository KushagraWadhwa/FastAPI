def test_login_rejects_invalid_password(client, create_account):
    account = create_account()

    response = client.post(
        "/auth/login",
        json={
            "email": account["email"],
            "password": "WrongPassword123",
        },
    )

    assert response.status_code == 401


def test_refresh_rotates_token_and_reuse_revokes_family(client, create_account):
    account = create_account()
    old_refresh_token = account["refresh_token"]

    response = client.post(
        "/auth/refresh",
        json={"refresh_token": old_refresh_token},
    )

    assert response.status_code == 200
    tokens = response.json()
    assert tokens["access_token"]
    assert tokens["refresh_token"] != old_refresh_token

    reused_response = client.post(
        "/auth/refresh",
        json={"refresh_token": old_refresh_token},
    )
    assert reused_response.status_code == 401

    family_token_response = client.post(
        "/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert family_token_response.status_code == 401


def test_logout_revokes_refresh_token_family(client, create_account):
    account = create_account()

    response = client.post(
        "/auth/logout",
        json={"refresh_token": account["refresh_token"]},
    )

    assert response.status_code == 204

    refresh_response = client.post(
        "/auth/refresh",
        json={"refresh_token": account["refresh_token"]},
    )
    assert refresh_response.status_code == 401
