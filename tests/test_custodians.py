"""Tests for custodian management endpoints."""


CUSTODIAN_PAYLOAD = {
    "first_name": "Jane",
    "last_name": "Doe",
    "email": "jane.doe@test.com",
    "department": "Finance",
    "title": "Controller",
    "data_sources": "Email, QuickBooks",
}


def _create_custodian(client, admin_headers, payload=None):
    return client.post("/custodians", json=payload or CUSTODIAN_PAYLOAD, headers=admin_headers)


def test_create_custodian(client, admin_headers):
    resp = _create_custodian(client, admin_headers)
    assert resp.status_code in (200, 201)
    data = resp.json()
    assert data["email"] == CUSTODIAN_PAYLOAD["email"]


def test_list_custodians(client, admin_headers):
    _create_custodian(client, admin_headers)
    resp = client.get("/custodians", headers=admin_headers)
    assert resp.status_code == 200
    data = resp.json()
    items = data if isinstance(data, list) else data.get("items", data.get("custodians", []))
    assert len(items) >= 1


def test_search_custodians(client, admin_headers):
    _create_custodian(client, admin_headers)
    resp = client.get("/custodians?search=jane", headers=admin_headers)
    assert resp.status_code == 200
    data = resp.json()
    items = data if isinstance(data, list) else data.get("items", data.get("custodians", []))
    assert len(items) >= 1


def test_update_custodian(client, admin_headers):
    create_resp = _create_custodian(client, admin_headers)
    custodian_id = create_resp.json()["id"]
    resp = client.put(
        f"/custodians/{custodian_id}",
        json={"title": "Senior Controller"},
        headers=admin_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["title"] == "Senior Controller"
