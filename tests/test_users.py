def _login_and_get_token(client, registered_user):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": registered_user["email"], "password": registered_user["password"]},
    )
    return response.json()["access_token"]


def test_get_my_profile(client, registered_user):
    token = _login_and_get_token(client, registered_user)
    response = client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    assert response.json()["email"] == registered_user["email"]


def test_get_profile_without_token_fails(client):
    response = client.get("/api/v1/users/me")
    assert response.status_code == 401


def test_get_profile_with_invalid_token_fails(client):
    response = client.get("/api/v1/users/me", headers={"Authorization": "Bearer invalid.token.here"})
    assert response.status_code == 401


def test_regular_user_cannot_list_all_users(client, registered_user):
    token = _login_and_get_token(client, registered_user)
    response = client.get("/api/v1/users", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 403


def test_update_own_profile(client, registered_user):
    token = _login_and_get_token(client, registered_user)
    response = client.patch(
        "/api/v1/users/me",
        json={"full_name": "Updated Name"},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["full_name"] == "Updated Name"


def test_user_cannot_deactivate_self_via_update(client, registered_user):
    token = _login_and_get_token(client, registered_user)
    response = client.patch(
        "/api/v1/users/me",
        json={"is_active": False},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["is_active"] is True