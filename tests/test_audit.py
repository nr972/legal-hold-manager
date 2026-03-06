"""Tests for audit log endpoints."""


def test_audit_log_records_actions(client, admin_headers):
    # Create a hold (should generate an audit entry)
    client.post(
        "/holds",
        json={
            "matter_name": "Audit Test Matter",
            "description": "Test",
            "trigger_event": "Test",
            "scope_data_types": "Email",
            "scope_subject_matter": "Test",
        },
        headers=admin_headers,
    )

    resp = client.get("/audit", headers=admin_headers)
    assert resp.status_code == 200
    data = resp.json()
    entries = data if isinstance(data, list) else data.get("items", data.get("entries", []))
    assert len(entries) >= 1


def test_audit_log_filter_by_action(client, admin_headers):
    client.post(
        "/holds",
        json={
            "matter_name": "Audit Filter Test",
            "description": "Test",
            "trigger_event": "Test",
            "scope_data_types": "Email",
            "scope_subject_matter": "Test",
        },
        headers=admin_headers,
    )

    resp = client.get("/audit?action=hold_created", headers=admin_headers)
    assert resp.status_code == 200


def test_non_admin_cannot_access_audit_log(client, custodian_headers):
    resp = client.get("/audit", headers=custodian_headers)
    assert resp.status_code == 403
