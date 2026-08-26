import pytest

DEFAULT_PASSWORD = "Password123!"
ADMIN_PASSWORD = "Admin123!"


def auth_headers(client, email: str, password: str) -> dict:
    response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def assert_password_not_in_response(data: dict) -> None:
    """Password (hashed or plain) must never be returned."""
    assert "password" not in data
    assert "hashed_password" not in data


def create_user_payload(**kwargs) -> dict:
    base = {
        "email": "newuser@testlab.com",
        "name": "New User",
        "password": "StrongPass123!",
        "role": "VIEWER",
        "is_active": True,
    }
    base.update(kwargs)
    return base


# --- AUTH ---


def test_unauthenticated_list_returns_401(client):
    response = client.get("/api/v1/users")
    assert response.status_code == 401


def test_unauthenticated_create_returns_401(client):
    response = client.post("/api/v1/users", json=create_user_payload())
    assert response.status_code == 401


def test_unauthenticated_get_returns_401(client):
    response = client.get("/api/v1/users/1")
    assert response.status_code == 401


def test_unauthenticated_update_returns_401(client):
    response = client.patch("/api/v1/users/1", json={"name": "X"})
    assert response.status_code == 401


def test_unauthenticated_delete_returns_401(client):
    response = client.delete("/api/v1/users/1")
    assert response.status_code == 401


# --- RBAC: NON-ADMIN ROLES ---
# List and Get are allowed for all authenticated users
# Create/Update/Delete are ADMIN only


def test_manager_cannot_create_update_delete(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)

    assert client.post(
        "/api/v1/users", json=create_user_payload(), headers=headers
    ).status_code == 403
    assert client.patch(
        "/api/v1/users/1", json={"name": "X"}, headers=headers
    ).status_code == 403
    assert client.delete("/api/v1/users/1", headers=headers).status_code == 403


def test_manager_can_list_and_get(client, manager_user, admin_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)

    list_resp = client.get("/api/v1/users", headers=headers)
    assert list_resp.status_code == 200

    first_user = list_resp.json()["items"][0]
    get_resp = client.get(f"/api/v1/users/{first_user['id']}", headers=headers)
    assert get_resp.status_code == 200


def test_qa_cannot_create_update_delete(client, qa_user):
    headers = auth_headers(client, "qa@testlab.com", DEFAULT_PASSWORD)

    assert client.post(
        "/api/v1/users", json=create_user_payload(), headers=headers
    ).status_code == 403
    assert client.patch(
        "/api/v1/users/1", json={"name": "X"}, headers=headers
    ).status_code == 403
    assert client.delete("/api/v1/users/1", headers=headers).status_code == 403


def test_qa_can_list_and_get(client, qa_user, admin_user):
    headers = auth_headers(client, "qa@testlab.com", DEFAULT_PASSWORD)

    list_resp = client.get("/api/v1/users", headers=headers)
    assert list_resp.status_code == 200

    first_user = list_resp.json()["items"][0]
    get_resp = client.get(f"/api/v1/users/{first_user['id']}", headers=headers)
    assert get_resp.status_code == 200


def test_viewer_cannot_create_update_delete(client, viewer_user):
    headers = auth_headers(client, "viewer@testlab.com", DEFAULT_PASSWORD)

    assert client.post(
        "/api/v1/users", json=create_user_payload(), headers=headers
    ).status_code == 403
    assert client.patch(
        "/api/v1/users/1", json={"name": "X"}, headers=headers
    ).status_code == 403
    assert client.delete("/api/v1/users/1", headers=headers).status_code == 403


def test_viewer_can_list_and_get(client, viewer_user, admin_user):
    headers = auth_headers(client, "viewer@testlab.com", DEFAULT_PASSWORD)

    list_resp = client.get("/api/v1/users", headers=headers)
    assert list_resp.status_code == 200

    first_user = list_resp.json()["items"][0]
    get_resp = client.get(f"/api/v1/users/{first_user['id']}", headers=headers)
    assert get_resp.status_code == 200


# --- LIST ---


def test_admin_can_list_users(client, admin_user, manager_user, qa_user, viewer_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    response = client.get("/api/v1/users", headers=headers)

    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert "page" in data
    assert "page_size" in data
    assert "pages" in data
    assert data["total"] >= 4  # admin, manager, qa, viewer fixtures

    for item in data["items"]:
        assert_password_not_in_response(item)


def test_admin_can_get_user(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)

    # Get first user from list
    list_resp = client.get("/api/v1/users", headers=headers)
    assert list_resp.status_code == 200
    first_user = list_resp.json()["items"][0]

    response = client.get(f"/api/v1/users/{first_user['id']}", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == first_user["id"]
    assert_password_not_in_response(data)


# --- VALIDATION ---


def test_invalid_email_returns_422(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    payload = create_user_payload(email="not-an-email")
    response = client.post("/api/v1/users", json=payload, headers=headers)
    assert response.status_code == 422


def test_missing_password_returns_422(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    payload = create_user_payload()
    del payload["password"]
    response = client.post("/api/v1/users", json=payload, headers=headers)
    assert response.status_code == 422


def test_short_password_returns_422(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    payload = create_user_payload(password="short")
    response = client.post("/api/v1/users", json=payload, headers=headers)
    assert response.status_code == 422


def test_empty_name_returns_422(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    payload = create_user_payload(name="   ")
    response = client.post("/api/v1/users", json=payload, headers=headers)
    assert response.status_code == 422


def test_invalid_role_returns_422(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    payload = create_user_payload(role="INVALID_ROLE")
    response = client.post("/api/v1/users", json=payload, headers=headers)
    assert response.status_code == 422


def test_extra_fields_forbidden_returns_422(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    payload = create_user_payload(unknown_field="value")
    response = client.post("/api/v1/users", json=payload, headers=headers)
    assert response.status_code == 422


# --- CREATE ---


def test_admin_can_create_user(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    payload = create_user_payload(
        email="created@testlab.com",
        name="Created User",
        role="QA",
    )
    response = client.post("/api/v1/users", json=payload, headers=headers)

    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "created@testlab.com"
    assert data["name"] == "Created User"
    assert data["role"] == "QA"
    assert data["is_active"] is True
    assert_password_not_in_response(data)

    # Verify created user can log in
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "created@testlab.com", "password": "StrongPass123!"},
    )
    assert login_resp.status_code == 200


def test_duplicate_email_returns_409(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)

    payload = create_user_payload(
        email="duplicate@testlab.com",
        name="Duplicate User",
    )

    # First creation
    resp1 = client.post("/api/v1/users", json=payload, headers=headers)
    assert resp1.status_code == 201

    # Second creation with same email
    resp2 = client.post("/api/v1/users", json=payload, headers=headers)
    assert resp2.status_code == 409


def test_password_never_returned_in_create_response(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    payload = create_user_payload(
        email="nopw@testlab.com",
        name="No Password Returned",
    )
    response = client.post("/api/v1/users", json=payload, headers=headers)
    assert response.status_code == 201
    assert_password_not_in_response(response.json())


# --- UPDATE ---


def test_admin_can_update_user(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)

    # Create user to update
    create_resp = client.post(
        "/api/v1/users",
        json=create_user_payload(
            email="toupdate@testlab.com",
            name="To Update",
        ),
        headers=headers,
    )
    assert create_resp.status_code == 201
    user_id = create_resp.json()["id"]

    # Update name and role
    response = client.patch(
        f"/api/v1/users/{user_id}",
        json={"name": "Updated Name", "role": "MANAGER"},
        headers=headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Name"
    assert data["role"] == "MANAGER"
    assert_password_not_in_response(data)


def test_admin_can_deactivate_user(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)

    create_resp = client.post(
        "/api/v1/users",
        json=create_user_payload(
            email="todeactivate@testlab.com",
            name="To Deactivate",
        ),
        headers=headers,
    )
    assert create_resp.status_code == 201
    user_id = create_resp.json()["id"]

    response = client.patch(
        f"/api/v1/users/{user_id}",
        json={"is_active": False},
        headers=headers,
    )
    assert response.status_code == 200
    assert response.json()["is_active"] is False


def test_admin_can_change_password(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)

    create_resp = client.post(
        "/api/v1/users",
        json=create_user_payload(
            email="pwchange@testlab.com",
            name="PW Change",
            password="OldPassword123!",
        ),
        headers=headers,
    )
    assert create_resp.status_code == 201
    user_id = create_resp.json()["id"]

    # Change password
    response = client.patch(
        f"/api/v1/users/{user_id}",
        json={"password": "NewPassword456!"},
        headers=headers,
    )
    assert response.status_code == 200
    assert_password_not_in_response(response.json())

    # Login with new password
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "pwchange@testlab.com", "password": "NewPassword456!"},
    )
    assert login_resp.status_code == 200


def test_cannot_deactivate_self(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)

    # Get current admin id
    list_resp = client.get("/api/v1/users", headers=headers)
    admin = next(
        u for u in list_resp.json()["items"] if u["email"] == "admin@testlab.com"
    )

    response = client.patch(
        f"/api/v1/users/{admin['id']}",
        json={"is_active": False},
        headers=headers,
    )
    assert response.status_code == 400


def test_cannot_change_own_role(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)

    list_resp = client.get("/api/v1/users", headers=headers)
    admin = next(
        u for u in list_resp.json()["items"] if u["email"] == "admin@testlab.com"
    )

    response = client.patch(
        f"/api/v1/users/{admin['id']}",
        json={"role": "VIEWER"},
        headers=headers,
    )
    assert response.status_code == 400


# --- DELETE ---


def test_admin_can_delete_user(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)

    # Create user with no references to other entities
    create_resp = client.post(
        "/api/v1/users",
        json=create_user_payload(
            email="todelete@testlab.com",
            name="To Delete",
        ),
        headers=headers,
    )
    assert create_resp.status_code == 201
    user_id = create_resp.json()["id"]

    response = client.delete(f"/api/v1/users/{user_id}", headers=headers)
    assert response.status_code == 204

    # Verify deleted
    get_resp = client.get(f"/api/v1/users/{user_id}", headers=headers)
    assert get_resp.status_code == 404


def test_cannot_delete_self(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)

    list_resp = client.get("/api/v1/users", headers=headers)
    admin = next(
        u for u in list_resp.json()["items"] if u["email"] == "admin@testlab.com"
    )

    response = client.delete(f"/api/v1/users/{admin['id']}", headers=headers)
    assert response.status_code == 400


def test_delete_user_with_references_returns_400(client, admin_user, manager_user):
    """Deleting user with projects/test cases/runs/bugs should fail gracefully."""
    admin_headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    manager_headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)

    # Find manager user
    list_resp = client.get("/api/v1/users", headers=admin_headers)
    manager = next(
        (u for u in list_resp.json()["items"] if u["email"] == "manager@testlab.com"),
        None,
    )

    if manager is None:
        pytest.skip("Manager user not found, skipping reference test")

    # Manager creates a project → references manager as owner
    project_resp = client.post(
        "/api/v1/projects",
        json={"name": "Ref Project", "key": "REFPRJ"},
        headers=manager_headers,
    )

    if project_resp.status_code != 201:
        pytest.skip("Could not create reference project")

    # Try to delete manager (should fail due to foreign key)
    response = client.delete(f"/api/v1/users/{manager['id']}", headers=admin_headers)
    assert response.status_code == 400
    assert "referenced" in response.json()["detail"].lower() or "cannot" in response.json()["detail"].lower()


def test_delete_nonexistent_user_returns_404(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    response = client.delete("/api/v1/users/999999", headers=headers)
    assert response.status_code == 404


# --- NOT FOUND ---


def test_get_nonexistent_user_returns_404(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    response = client.get("/api/v1/users/999999", headers=headers)
    assert response.status_code == 404


def test_update_nonexistent_user_returns_404(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    response = client.patch(
        "/api/v1/users/999999", json={"name": "X"}, headers=headers
    )
    assert response.status_code == 404


# --- SEARCH & FILTERS ---


def test_search_by_email_works(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)

    # Create user with unique email
    create_resp = client.post(
        "/api/v1/users",
        json=create_user_payload(
            email="unique_email_xyz@testlab.com",
            name="Unique User",
        ),
        headers=headers,
    )
    assert create_resp.status_code == 201

    response = client.get(
        "/api/v1/users?search=unique_email_xyz", headers=headers
    )
    assert response.status_code == 200
    items = response.json()["items"]
    assert len(items) >= 1
    assert any("unique_email_xyz" in u["email"] for u in items)


def test_search_by_name_works(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)

    # Search for admin by name
    response = client.get("/api/v1/users?search=Admin", headers=headers)
    assert response.status_code == 200
    items = response.json()["items"]
    assert len(items) >= 1
    assert any(u["name"] == "Admin" for u in items)


def test_role_filter_works(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)

    response = client.get("/api/v1/users?role=VIEWER", headers=headers)
    assert response.status_code == 200
    items = response.json()["items"]
    assert all(u["role"] == "VIEWER" for u in items)


def test_active_filter_works(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)

    response = client.get("/api/v1/users?is_active=true", headers=headers)
    assert response.status_code == 200
    items = response.json()["items"]
    assert all(u["is_active"] is True for u in items)


def test_pagination_works(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)

    response = client.get("/api/v1/users?page=1&page_size=2", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["page"] == 1
    assert data["page_size"] == 2
    assert len(data["items"]) <= 2


# --- EXISTING FUNCTIONALITY NOT BROKEN ---


def test_existing_login_still_works(client, admin_user):
    """Verify auth still works after adding Users API."""
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    assert "Authorization" in headers


def test_existing_me_endpoint_still_works(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    response = client.get("/api/v1/auth/me", headers=headers)
    assert response.status_code == 200
    assert response.json()["email"] == "admin@testlab.com"