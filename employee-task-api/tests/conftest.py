import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.models.user import User
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

@pytest.fixture
def test_engine():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    yield engine
    engine.dispose()

@pytest.fixture
def client(test_engine, monkeypatch):
    monkeypatch.setenv(
        "JWT_SECRET_KEY",
        "test-only-signing-key-with-at-least-32-bytes",
    )
    app = create_app(test_engine)

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def create_account(client):
    counter = 0

    def factory(role="EMPLOYEE", department="Engineering"):
        nonlocal counter
        counter += 1
        email = f"user{counter}@example.com"
        password = "Learning123"

        response = client.post(
            "/users",
            json={
                "name": f"Test User {counter}",
                "email": email,
                "password": password,
                "department": department,
            },
        )
        assert response.status_code == 201
        account = response.json()

        with client.app.state.session_factory() as db:
            user = db.get(User, account["id"])
            assert user is not None
            user.role = role
            db.commit()

        response = client.post(
            "/auth/login",
            json={"email": email, "password": password},
        )
        assert response.status_code == 200
        tokens = response.json()
        account.update(
            {
                "headers": {
                    "Authorization": f"Bearer {tokens['access_token']}"
                },
                "refresh_token": tokens["refresh_token"],
            }
        )
        return account

    return factory