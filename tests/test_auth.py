"""Tests for /api/v1/auth — register, login, token refresh."""


# ── Register ──────────────────────────────────────────────────────────────────

def test_register_creates_customer(client):
    resp = client.post("/api/v1/auth/register", json={
        "email": "new@test.com",
        "password": "password123",
        "full_name": "New User",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "new@test.com"
    assert data["role"] == "customer"
    assert data["is_active"] is True
    assert "hashed_password" not in data


def test_register_duplicate_email_returns_409(client, customer_user):
    resp = client.post("/api/v1/auth/register", json={
        "email": "customer@test.com",
        "password": "other12345",
        "full_name": "Duplicate",
    })
    assert resp.status_code == 409


def test_register_invalid_email_returns_422(client):
    resp = client.post("/api/v1/auth/register", json={
        "email": "not-an-email",
        "password": "password123",
        "full_name": "Test",
    })
    assert resp.status_code == 422


def test_register_short_password_returns_422(client):
    resp = client.post("/api/v1/auth/register", json={
        "email": "test@test.com",
        "password": "short",
        "full_name": "Test",
    })
    assert resp.status_code == 422


# ── Login ─────────────────────────────────────────────────────────────────────

def test_login_returns_tokens(client, customer_user):
    resp = client.post("/api/v1/auth/login", json={
        "email": "customer@test.com",
        "password": "customerpass123",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password_returns_401(client, customer_user):
    resp = client.post("/api/v1/auth/login", json={
        "email": "customer@test.com",
        "password": "wrongpassword",
    })
    assert resp.status_code == 401


def test_login_nonexistent_user_returns_401(client):
    resp = client.post("/api/v1/auth/login", json={
        "email": "ghost@test.com",
        "password": "password123",
    })
    assert resp.status_code == 401


def test_login_inactive_user_returns_403(client, db):
    from app.models.user import User
    from app.core.security import hash_password

    user = User(
        email="inactive@test.com",
        hashed_password=hash_password("pass12345"),
        full_name="Inactive",
        is_active=False,
    )
    db.add(user)
    db.commit()

    resp = client.post("/api/v1/auth/login", json={
        "email": "inactive@test.com",
        "password": "pass12345",
    })
    assert resp.status_code == 403


# ── Refresh token ─────────────────────────────────────────────────────────────

def test_refresh_returns_new_access_token(client, customer_user):
    login = client.post("/api/v1/auth/login", json={
        "email": "customer@test.com",
        "password": "customerpass123",
    }).json()
    resp = client.post("/api/v1/auth/refresh", json={"refresh_token": login["refresh_token"]})
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_refresh_with_access_token_returns_401(client, customer_token):
    """Access tokens must be rejected by the refresh endpoint."""
    resp = client.post("/api/v1/auth/refresh", json={"refresh_token": customer_token})
    assert resp.status_code == 401


def test_refresh_with_garbage_token_returns_401(client):
    resp = client.post("/api/v1/auth/refresh", json={"refresh_token": "garbage.token.here"})
    assert resp.status_code == 401


# ── Protected route guards ────────────────────────────────────────────────────

def test_get_me_without_token_returns_403(client):
    resp = client.get("/api/v1/users/me")
    assert resp.status_code == 403


def test_get_me_with_invalid_token_returns_401(client):
    resp = client.get("/api/v1/users/me", headers={"Authorization": "Bearer invalid.token"})
    assert resp.status_code == 401


def test_get_me_with_valid_token_returns_user(client, customer_token):
    resp = client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {customer_token}"})
    assert resp.status_code == 200
    assert resp.json()["email"] == "customer@test.com"
