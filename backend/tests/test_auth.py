
from uuid import uuid4

import pytest

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.main import app
from app.database import get_db, get_engine
from app.models import User, UserProfile
from app.core.security import hash_password, verify_password


PASSWORD = "FitAgentTest2026!"


@pytest.fixture
def auth_context():
    with get_engine().connect() as connection:
        transaction = connection.begin()

        def override_get_db():
            with Session(
                bind=connection,
                join_transaction_mode="create_savepoint"
            ) as session:
                yield session

        app.dependency_overrides[get_db] = override_get_db

        try:
            with TestClient(app) as client:
                yield client, connection
        finally:
            app.dependency_overrides.pop(get_db, None)
            transaction.rollback()


def test_password_hashing():
    hashed = hash_password(PASSWORD)

    assert hashed != PASSWORD
    assert verify_password(PASSWORD, hashed)
    assert not verify_password("wrong-password", hashed)


def test_successful_registration(auth_context):
    client, connection = auth_context

    email = f"test-{uuid4().hex}@example.com"

    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": PASSWORD
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["email"] == email
    assert set(data) == {"id", "email", "created_at"}

    record = connection.execute(
        select(
            User.password_hash,
            UserProfile.id
        )
        .join(
            UserProfile,
            User.id == UserProfile.user_id
        )
        .where(User.email == email)
    ).one()

    assert record[0] != PASSWORD
    assert verify_password(PASSWORD, record[0])
    assert record[1] is not None


def test_duplicate_registration(auth_context):
    client, _ = auth_context

    payload = {
        "email": f"test-{uuid4().hex}@example.com",
        "password": PASSWORD
    }

    first = client.post(
        "/api/v1/auth/register",
        json=payload
    )

    second = client.post(
        "/api/v1/auth/register",
        json=payload
    )

    assert first.status_code == 201
    assert second.status_code == 409


def test_invalid_registration(auth_context):
    client, _ = auth_context

    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "invalid-email",
            "password": "short-pw"
        }
    )

    assert response.status_code == 422
    assert "short-pw" not in response.text


import secrets
import jwt

from datetime import datetime, timedelta, timezone

from app.core.security import ALGORITHM, ISSUER, AUDIENCE


@pytest.fixture
def jwt_key(monkeypatch):
    key = secrets.token_hex(32)
    monkeypatch.setenv("JWT_SECRET_KEY", key)
    return key


def create_test_account(client):
    email = f"test-{uuid4().hex}@example.com"

    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": PASSWORD
        }
    )

    assert response.status_code == 201

    return email, response.json()["id"]


def test_login_and_current_user(auth_context, jwt_key):
    client, _ = auth_context

    email, user_id = create_test_account(client)

    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": PASSWORD
        }
    )

    assert login.status_code == 200

    token = login.json()["access_token"]

    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["id"] == user_id
    assert response.json()["email"] == email
    assert "password_hash" not in response.json()


def test_invalid_login(auth_context):
    client, _ = auth_context

    email, _ = create_test_account(client)

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": "incorrect-password"
        }
    )

    assert response.status_code == 401


def test_missing_access_token(auth_context):
    client, _ = auth_context

    response = client.get("/api/v1/users/me")

    assert response.status_code == 401


def test_invalid_token_signature(auth_context, jwt_key):
    client, _ = auth_context

    _, user_id = create_test_account(client)

    now = datetime.now(timezone.utc)

    token = jwt.encode(
        {
            "sub": user_id,
            "iat": now,
            "exp": now + timedelta(minutes=30),
            "iss": ISSUER,
            "aud": AUDIENCE,
            "type": "access"
        },
        secrets.token_hex(32),
        algorithm=ALGORITHM
    )

    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401


def test_expired_token(auth_context, jwt_key):
    client, _ = auth_context

    _, user_id = create_test_account(client)

    now = datetime.now(timezone.utc)

    token = jwt.encode(
        {
            "sub": user_id,
            "iat": now - timedelta(hours=1),
            "exp": now - timedelta(minutes=1),
            "iss": ISSUER,
            "aud": AUDIENCE,
            "type": "access"
        },
        jwt_key,
        algorithm=ALGORITHM
    )

    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401
