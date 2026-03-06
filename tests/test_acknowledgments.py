"""Tests for hold acknowledgment endpoints."""


def _setup_hold_with_custodian(client, admin_headers, db, custodian_setup):
    """Helper: create hold and assign the test custodian."""
    custodian, user = custodian_setup

    hold_resp = client.post(
        "/holds",
        json={
            "matter_name": "Ack Test Matter",
            "description": "Test",
            "trigger_event": "Test",
            "scope_data_types": "Email",
            "scope_subject_matter": "Test",
        },
        headers=admin_headers,
    )
    hold_id = hold_resp.json()["id"]

    client.post(
        f"/holds/{hold_id}/custodians",
        json={"custodian_ids": [custodian.id]},
        headers=admin_headers,
    )
    return hold_id, custodian


def test_custodian_acknowledges_hold(client, admin_headers, custodian_headers, db, custodian_setup):
    hold_id, custodian = _setup_hold_with_custodian(
        client, admin_headers, db, custodian_setup
    )
    resp = client.post(f"/acknowledge/{hold_id}", headers=custodian_headers)
    assert resp.status_code == 200


def test_custodian_cannot_acknowledge_unassigned_hold(client, admin_headers, custodian_headers, db):
    # Create a hold without assigning the custodian
    hold_resp = client.post(
        "/holds",
        json={
            "matter_name": "Unassigned Hold",
            "description": "Test",
            "trigger_event": "Test",
            "scope_data_types": "Email",
            "scope_subject_matter": "Test",
        },
        headers=admin_headers,
    )
    hold_id = hold_resp.json()["id"]

    resp = client.post(f"/acknowledge/{hold_id}", headers=custodian_headers)
    assert resp.status_code in (403, 404)


def test_my_holds_endpoint(client, admin_headers, custodian_headers, db, custodian_setup):
    hold_id, _ = _setup_hold_with_custodian(client, admin_headers, db, custodian_setup)
    resp = client.get("/my-holds", headers=custodian_headers)
    assert resp.status_code == 200
    data = resp.json()
    holds = data if isinstance(data, list) else data.get("items", data.get("holds", []))
    assert len(holds) >= 1
