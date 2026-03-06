import requests


class APIError(Exception):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"API error {status_code}: {detail}")


class APIClient:
    def __init__(self, base_url: str, token: str | None = None):
        self.base_url = base_url.rstrip("/")
        self.token = token

    def _headers(self) -> dict:
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _request(self, method: str, path: str, **kwargs) -> dict | list:
        url = f"{self.base_url}{path}"
        headers = kwargs.pop("headers", self._headers())
        resp = requests.request(method, url, headers=headers, **kwargs)
        if resp.status_code >= 400:
            try:
                detail = resp.json().get("detail", resp.text)
            except Exception:
                detail = resp.text
            raise APIError(resp.status_code, detail)
        if resp.status_code == 204 or not resp.content:
            return {}
        return resp.json()

    # --- Auth ---
    def login(self, email: str, password: str) -> dict:
        return self._request(
            "POST",
            "/auth/login",
            data={"username": email, "password": password},
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )

    def create_user(self, email: str, password: str, role: str, custodian_id: int | None = None) -> dict:
        payload = {"email": email, "password": password, "role": role}
        if custodian_id is not None:
            payload["custodian_id"] = custodian_id
        return self._request("POST", "/auth/users", json=payload)

    # --- Holds ---
    def create_hold(self, data: dict) -> dict:
        return self._request("POST", "/holds", json=data)

    def list_holds(self, status: str | None = None) -> list:
        params = {}
        if status:
            params["status"] = status
        return self._request("GET", "/holds", params=params)

    def get_hold(self, hold_id: int) -> dict:
        return self._request("GET", f"/holds/{hold_id}")

    def update_hold(self, hold_id: int, data: dict) -> dict:
        return self._request("PUT", f"/holds/{hold_id}", json=data)

    def release_hold(self, hold_id: int) -> dict:
        return self._request("POST", f"/holds/{hold_id}/release")

    def suspend_hold(self, hold_id: int) -> dict:
        return self._request("POST", f"/holds/{hold_id}/suspend")

    def assign_custodians(self, hold_id: int, custodian_ids: list[int]) -> dict:
        return self._request("POST", f"/holds/{hold_id}/custodians", json={"custodian_ids": custodian_ids})

    def remove_custodian_from_hold(self, hold_id: int, custodian_id: int) -> dict:
        return self._request("DELETE", f"/holds/{hold_id}/custodians/{custodian_id}")

    def send_notice(self, hold_id: int, subject: str, body_template: str) -> dict:
        return self._request("POST", f"/holds/{hold_id}/notices", json={"subject": subject, "body_template": body_template})

    def list_notices(self, hold_id: int) -> list:
        return self._request("GET", f"/holds/{hold_id}/notices")

    def send_reminder(self, hold_id: int) -> dict:
        return self._request("POST", f"/holds/{hold_id}/remind")

    def create_reminder_schedule(self, hold_id: int, frequency_days: int) -> dict:
        return self._request("POST", f"/holds/{hold_id}/reminders", json={"frequency_days": frequency_days})

    def list_reminder_schedules(self, hold_id: int) -> list:
        return self._request("GET", f"/holds/{hold_id}/reminders")

    # --- Custodians ---
    def list_custodians(self, search: str | None = None) -> list:
        params = {}
        if search:
            params["search"] = search
        return self._request("GET", "/custodians", params=params)

    def create_custodian(self, data: dict) -> dict:
        return self._request("POST", "/custodians", json=data)

    def get_custodian(self, custodian_id: int) -> dict:
        return self._request("GET", f"/custodians/{custodian_id}")

    def update_custodian(self, custodian_id: int, data: dict) -> dict:
        return self._request("PUT", f"/custodians/{custodian_id}", json=data)

    # --- Custodian role ---
    def acknowledge_hold(self, hold_id: int) -> dict:
        return self._request("POST", f"/acknowledge/{hold_id}")

    def my_holds(self) -> list:
        return self._request("GET", "/my-holds")

    # --- Dashboard ---
    def dashboard_summary(self) -> dict:
        return self._request("GET", "/dashboard/summary")

    def dashboard_holds_overview(self) -> list:
        return self._request("GET", "/dashboard/holds-overview")

    def dashboard_overdue(self) -> list:
        return self._request("GET", "/dashboard/overdue")

    # --- Audit ---
    def audit_log(self, action: str | None = None, entity_type: str | None = None, skip: int = 0, limit: int = 50) -> list:
        params = {"skip": skip, "limit": limit}
        if action:
            params["action"] = action
        if entity_type:
            params["entity_type"] = entity_type
        return self._request("GET", "/audit", params=params)

    # --- Simulated Emails ---
    def simulated_emails(self) -> list:
        return self._request("GET", "/simulated-emails")

    # --- Shutdown ---
    def shutdown(self) -> dict:
        return self._request("POST", "/api/v1/shutdown")

    # --- Health ---
    def health(self) -> dict:
        return self._request("GET", "/health")
