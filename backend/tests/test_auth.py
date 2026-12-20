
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


def login_test_user(client):
    email, user_id = create_test_account(client)

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": PASSWORD
        }
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return user_id, {
        "Authorization": f"Bearer {token}"
    }


def test_read_fitness_profile(auth_context, jwt_key):
    client, _ = auth_context

    user_id, headers = login_test_user(client)

    response = client.get(
        "/api/v1/users/me/profile",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["user_id"] == user_id


def test_update_fitness_profile(auth_context, jwt_key):
    client, _ = auth_context

    _, headers = login_test_user(client)

    response = client.patch(
        "/api/v1/users/me/profile",
        headers=headers,
        json={
            "display_name": "Test Athlete",
            "experience_level": "intermediate",
            "fitness_goal": "Build strength",
            "preferred_weight_unit": "lb"
        }
    )

    assert response.status_code == 200
    assert response.json()["display_name"] == "Test Athlete"

    partial_update = client.patch(
        "/api/v1/users/me/profile",
        headers=headers,
        json={"preferred_weight_unit": "kg"}
    )

    assert partial_update.status_code == 200
    assert partial_update.json()["preferred_weight_unit"] == "kg"
    assert partial_update.json()["display_name"] == "Test Athlete"


def test_profile_requires_authentication(auth_context):
    client, _ = auth_context

    response = client.get("/api/v1/users/me/profile")

    assert response.status_code == 401

    update = client.patch(
        "/api/v1/users/me/profile",
        json={"display_name": "Unauthorized"}
    )

    assert update.status_code == 401


def test_invalid_fitness_profile(auth_context, jwt_key):
    client, _ = auth_context

    _, headers = login_test_user(client)

    response = client.patch(
        "/api/v1/users/me/profile",
        headers=headers,
        json={"preferred_weight_unit": "invalid"}
    )

    assert response.status_code == 422


def test_profile_data_isolation(auth_context, jwt_key):
    client, _ = auth_context

    user_a, headers_a = login_test_user(client)
    user_b, headers_b = login_test_user(client)

    update = client.patch(
        "/api/v1/users/me/profile",
        headers=headers_a,
        json={"display_name": "User A"}
    )

    assert update.status_code == 200

    response = client.get(
        "/api/v1/users/me/profile",
        headers=headers_b
    )

    assert response.status_code == 200
    assert response.json()["user_id"] == user_b
    assert response.json()["user_id"] != user_a
    assert response.json()["display_name"] is None

    forbidden_update = client.patch(
        "/api/v1/users/me/profile",
        headers=headers_b,
        json={"user_id": user_a}
    )

    assert forbidden_update.status_code == 422


from app.models import Exercise


@pytest.fixture
def exercise_catalog(auth_context, jwt_key):
    client, connection = auth_context

    _, headers = login_test_user(client)

    prefix = f"Test-{uuid4().hex}"
    group = f"group-{uuid4().hex[:8]}"
    equipment = f"equipment-{uuid4().hex[:8]}"

    rows = [
        {
            "id": uuid4(),
            "name": f"{prefix} Bench",
            "muscle_group": group,
            "exercise_type": "strength",
            "equipment": equipment
        },
        {
            "id": uuid4(),
            "name": f"{prefix} Fly",
            "muscle_group": group,
            "exercise_type": "strength",
            "equipment": "cable"
        },
        {
            "id": uuid4(),
            "name": f"{prefix} Row",
            "muscle_group": "back",
            "exercise_type": "strength",
            "equipment": equipment
        }
    ]

    connection.execute(
        Exercise.__table__.insert(),
        rows
    )

    return client, headers, prefix, group, equipment, rows


def test_exercise_catalog_filters(exercise_catalog):
    client, headers, prefix, group, equipment, _ = exercise_catalog

    cases = [
        ({"q": prefix.lower()}, 3),
        ({"muscle_group": group}, 2),
        ({"equipment": equipment}, 2),
        ({
            "muscle_group": group,
            "equipment": equipment
        }, 1)
    ]

    for params, expected_total in cases:
        response = client.get(
            "/api/v1/exercises",
            headers=headers,
            params=params
        )

        assert response.status_code == 200
        assert response.json()["total"] == expected_total


def test_exercise_pagination(exercise_catalog):
    client, headers, prefix, _, _, _ = exercise_catalog

    response = client.get(
        "/api/v1/exercises",
        headers=headers,
        params={
            "q": prefix,
            "limit": 1,
            "offset": 1
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 3
    assert len(data["items"]) == 1
    assert data["items"][0]["name"] == f"{prefix} Fly"


def test_exercise_detail(exercise_catalog):
    client, headers, _, _, _, rows = exercise_catalog

    exercise_id = rows[0]["id"]

    response = client.get(
        f"/api/v1/exercises/{exercise_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["id"] == str(exercise_id)


def test_exercise_not_found(exercise_catalog):
    client, headers, _, _, _, _ = exercise_catalog

    response = client.get(
        f"/api/v1/exercises/{uuid4()}",
        headers=headers
    )

    assert response.status_code == 404


def test_exercise_requires_authentication(auth_context):
    client, _ = auth_context

    response = client.get("/api/v1/exercises")

    assert response.status_code == 401


def test_invalid_exercise_pagination(exercise_catalog):
    client, headers, _, _, _, _ = exercise_catalog

    response = client.get(
        "/api/v1/exercises",
        headers=headers,
        params={"limit": 0}
    )

    assert response.status_code == 422
