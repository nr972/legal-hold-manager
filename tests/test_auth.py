"""Tests for authentication endpoints."""


def test_login_valid_credentials(client):
    resp = client.post("/auth/login", data={"username": "admin@test.com", "password": "admin123"})
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_credentials(client):
    resp = client.post("/auth/login", data={"username": "admin@test.com", "password": "wrong"})
    assert resp.status_code == 401


def test_login_nonexistent_user(client):
    resp = client.post(
        "/auth/login", data={"username": "nobody@test.com", "password": "password"}
    )
    assert resp.status_code == 401


def test_protected_endpoint_without_token(client):
    resp = client.get("/holds")
    assert resp.status_code == 401


def test_protected_endpoint_with_invalid_token(client):
    resp = client.get("/holds", headers={"Authorization": "Bearer invalidtoken"})
    assert resp.status_code == 401


def test_admin_endpoint_with_custodian_token(client, custodian_headers):
    resp = client.get("/audit", headers=custodian_headers)
    assert resp.status_code == 403


def test_create_user_by_admin(client, admin_headers):
    resp = client.post(
        "/auth/users",
        json={"email": "newuser@test.com", "password": "pass123", "role": "admin"},
        headers=admin_headers,
    )
    assert resp.status_code in (200, 201)
    data = resp.json()
    assert data["email"] == "newuser@test.com"
