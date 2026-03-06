"""Tests for hold notice endpoints."""


def test_create_and_send_notice(client, admin_headers, db):
    from lhm_app.models import Custodian, HoldCustodian

    # Create a custodian assigned to a hold
    custodian = Custodian(
        first_name="Notice",
        last_name="Test",
        email="notice@test.com",
        department="Legal",
    )
    db.add(custodian)
    db.commit()
    db.refresh(custodian)

    # Create a hold
    hold_resp = client.post(
        "/holds",
        json={
            "matter_name": "Notice Test Matter",
            "description": "Test",
            "trigger_event": "Test",
            "scope_data_types": "Email",
            "scope_subject_matter": "Test",
        },
        headers=admin_headers,
    )
    hold_id = hold_resp.json()["id"]

    # Assign custodian
    client.post(
        f"/holds/{hold_id}/custodians",
        json={"custodian_ids": [custodian.id]},
        headers=admin_headers,
    )

    # Send notice
    resp = client.post(
        f"/holds/{hold_id}/notices",
        json={
            "subject": "Legal Hold Notice",
            "body_template": "You are hereby notified of a legal hold.",
        },
        headers=admin_headers,
    )
    assert resp.status_code in (200, 201)


def test_simulated_emails_created(client, admin_headers, db):
    from lhm_app.models import Custodian

    custodian = Custodian(
        first_name="Email",
        last_name="Test",
        email="emailtest@test.com",
        department="Legal",
    )
    db.add(custodian)
    db.commit()
    db.refresh(custodian)

    hold_resp = client.post(
        "/holds",
        json={
            "matter_name": "Email Test Matter",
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

    client.post(
        f"/holds/{hold_id}/notices",
        json={
            "subject": "Hold Notice",
            "body_template": "Please preserve all documents.",
        },
        headers=admin_headers,
    )

    # Check simulated emails
    resp = client.get("/simulated-emails", headers=admin_headers)
    assert resp.status_code == 200
    data = resp.json()
    emails = data if isinstance(data, list) else data.get("items", data.get("emails", []))
    assert len(emails) >= 1
