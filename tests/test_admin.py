from app.crud.user import get_user_by_email
from app.models.user import RoleEnum


def _login(client, email, password):
    response = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    return response.json()["access_token"]


def _make_admin(db_session, email):
    user = get_user_by_email(db_session, email)
    user.role = RoleEnum.ADMIN
    db_session.commit()
    return user


def test_non_admin_cannot_access_admin_routes(client, registered_user):
    token = _login(client, registered_user["email"], registered_user["password"])
    response = client.get("/api/v1/admin/audit-logs", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403


def test_admin_can_change_user_role(client, db_session, registered_user):
    admin_user = _make_admin(db_session, registered_user["email"])
    admin_token = _login(client, registered_user["email"], registered_user["password"])

    client.post(
        "/api/v1/auth/register",
        json={"full_name": "Manager Candidate", "email": "manager@example.com", "password": "ManagerPass123"},
    )
    target_user = get_user_by_email(db_session, "manager@example.com")

    response = client.patch(
        f"/api/v1/admin/users/{target_user.id}/role",
        json={"role": "manager"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response.status_code == 200
    assert response.json()["role"] == "manager"


def test_audit_log_created_on_login(client, db_session, registered_user):
    admin_user = _make_admin(db_session, registered_user["email"])
    admin_token = _login(client, registered_user["email"], registered_user["password"])

    response = client.get("/api/v1/admin/audit-logs", headers={"Authorization": f"Bearer {admin_token}"})

    assert response.status_code == 200
    actions = [log["action"] for log in response.json()]
    assert "LOGIN_SUCCESS" in actions
    assert "USER_REGISTERED" in actions