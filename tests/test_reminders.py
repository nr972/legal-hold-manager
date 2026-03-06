"""Tests for reminder schedule endpoints."""


def test_create_reminder_schedule(client, admin_headers):
    # Create a hold first
    hold_resp = client.post(
        "/holds",
        json={
            "matter_name": "Reminder Test Matter",
            "description": "Test",
            "trigger_event": "Test",
            "scope_data_types": "Email",
            "scope_subject_matter": "Test",
        },
        headers=admin_headers,
    )
    hold_id = hold_resp.json()["id"]

    resp = client.post(
        f"/holds/{hold_id}/reminders",
        json={"frequency_days": 7},
        headers=admin_headers,
    )
    assert resp.status_code in (200, 201)
    data = resp.json()
    assert data["hold_id"] == hold_id
    assert data["frequency_days"] == 7


def test_process_due_reminders(client, admin_headers):
    # Create hold + reminder
    hold_resp = client.post(
        "/holds",
        json={
            "matter_name": "Process Reminder Test",
            "description": "Test",
            "trigger_event": "Test",
            "scope_data_types": "Email",
            "scope_subject_matter": "Test",
        },
        headers=admin_headers,
    )
    hold_id = hold_resp.json()["id"]

    client.post(
        f"/holds/{hold_id}/reminders",
        json={"frequency_days": 0},
        headers=admin_headers,
    )

    # Trigger processing
    resp = client.post("/reminders/process", headers=admin_headers)
    assert resp.status_code == 200
