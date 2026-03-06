"""Tests for hold management endpoints."""

import pytest

HOLD_PAYLOAD = {
    "matter_name": "Test Matter v. Defendant",
    "description": "A test legal hold",
    "trigger_event": "Lawsuit filed",
    "scope_data_types": "Email, Slack",
    "scope_date_start": "2024-01-01",
    "scope_date_end": None,
    "scope_subject_matter": "All relevant communications",
}


def _create_hold(client, admin_headers, payload=None):
    return client.post("/holds", json=payload or HOLD_PAYLOAD, headers=admin_headers)


def test_create_hold(client, admin_headers):
    resp = _create_hold(client, admin_headers)
    assert resp.status_code in (200, 201)
    data = resp.json()
    assert data["matter_name"] == HOLD_PAYLOAD["matter_name"]
    assert data["status"] == "active"


def test_list_holds(client, admin_headers):
    _create_hold(client, admin_headers)
    resp = client.get("/holds", headers=admin_headers)
    assert resp.status_code == 200
    data = resp.json()
    # Response could be a list or paginated dict
    items = data if isinstance(data, list) else data.get("items", data.get("holds", []))
    assert len(items) >= 1


def test_get_hold_detail(client, admin_headers):
    create_resp = _create_hold(client, admin_headers)
    hold_id = create_resp.json()["id"]
    resp = client.get(f"/holds/{hold_id}", headers=admin_headers)
    assert resp.status_code == 200
    assert resp.json()["id"] == hold_id


def test_update_hold(client, admin_headers):
    create_resp = _create_hold(client, admin_headers)
    hold_id = create_resp.json()["id"]
    resp = client.put(
        f"/holds/{hold_id}",
        json={"description": "Updated description"},
        headers=admin_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["description"] == "Updated description"


def test_release_hold(client, admin_headers):
    create_resp = _create_hold(client, admin_headers)
    hold_id = create_resp.json()["id"]
    resp = client.post(f"/holds/{hold_id}/release", headers=admin_headers)
    assert resp.status_code == 200
    assert resp.json()["status"] == "released"


def test_suspend_hold(client, admin_headers):
    create_resp = _create_hold(client, admin_headers)
    hold_id = create_resp.json()["id"]
    resp = client.post(f"/holds/{hold_id}/suspend", headers=admin_headers)
    assert resp.status_code == 200
    assert resp.json()["status"] == "suspended"


def test_assign_custodians(client, admin_headers, db):
    from lhm_app.models import Custodian

    custodian = Custodian(
        first_name="Assign",
        last_name="Test",
        email="assign@test.com",
        department="Legal",
    )
    db.add(custodian)
    db.commit()
    db.refresh(custodian)

    create_resp = _create_hold(client, admin_headers)
    hold_id = create_resp.json()["id"]
    resp = client.post(
        f"/holds/{hold_id}/custodians",
        json={"custodian_ids": [custodian.id]},
        headers=admin_headers,
    )
    assert resp.status_code in (200, 201)


def test_remove_custodian(client, admin_headers, db):
    from lhm_app.models import Custodian

    custodian = Custodian(
        first_name="Remove",
        last_name="Test",
        email="remove@test.com",
        department="Legal",
    )
    db.add(custodian)
    db.commit()
    db.refresh(custodian)

    create_resp = _create_hold(client, admin_headers)
    hold_id = create_resp.json()["id"]
    # Assign first
    client.post(
        f"/holds/{hold_id}/custodians",
        json={"custodian_ids": [custodian.id]},
        headers=admin_headers,
    )
    # Remove
    resp = client.delete(
        f"/holds/{hold_id}/custodians/{custodian.id}",
        headers=admin_headers,
    )
    assert resp.status_code == 204
