import pytest

DEFAULT_PASSWORD = "Password123!"
ADMIN_PASSWORD = "Admin123!"


def auth_headers(client, email: str, password: str) -> dict:
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )

    assert response.status_code == 200, response.text

    return {
        "Authorization": f"Bearer {response.json()['access_token']}",
    }


def project_payload(
    name: str = "TestLab Demo",
    key: str = "TLD",
    description: str = "Demo project for QA automation",
) -> dict:
    return {
        "name": name,
        "key": key,
        "description": description,
    }


def create_project(client, headers: dict, **kwargs):
    payload = project_payload(**kwargs)
    return client.post("/api/v1/projects", json=payload, headers=headers)


# Authentication


def test_unauthenticated_user_cannot_create_project(client):
    response = client.post(
        "/api/v1/projects",
        json=project_payload(),
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"


# Create


def test_manager_can_create_project(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)

    response = create_project(client, headers)

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "TestLab Demo"
    assert data["key"] == "TLD"
    assert data["description"] == "Demo project for QA automation"
    assert data["owner_id"] == manager_user.id
    assert data["is_active"] is True


def test_admin_can_create_project(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)

    response = create_project(
        client,
        headers,
        name="Admin Project",
        key="ADM",
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "Admin Project"
    assert data["key"] == "ADM"
    assert data["owner_id"] == admin_user.id


def test_qa_cannot_create_project(client, qa_user):
    headers = auth_headers(client, "qa@testlab.com", DEFAULT_PASSWORD)

    response = create_project(client, headers)

    assert response.status_code == 403


def test_viewer_cannot_create_project(client, viewer_user):
    headers = auth_headers(client, "viewer@testlab.com", DEFAULT_PASSWORD)

    response = create_project(client, headers)

    assert response.status_code == 403


# Validation


def test_missing_required_fields_return_422(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)

    response = client.post(
        "/api/v1/projects",
        json={"description": "No name and key"},
        headers=headers,
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "Validation error"


def test_empty_name_returns_422(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)

    response = client.post(
        "/api/v1/projects",
        json={
            "name": "   ",
            "key": "ABC",
        },
        headers=headers,
    )

    assert response.status_code == 422


def test_name_too_long_returns_422(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)

    response = client.post(
        "/api/v1/projects",
        json={
            "name": "x" * 201,
            "key": "ABC",
        },
        headers=headers,
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "invalid_key",
    [
        "1AB",
        "ab",
        "A",
        "A" * 11,
        "AB C",
        "A-B",
        "ключ",
    ],
)
def test_invalid_key_returns_422(client, manager_user, invalid_key):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)

    response = client.post(
        "/api/v1/projects",
        json={
            "name": "Valid Name",
            "key": invalid_key,
        },
        headers=headers,
    )

    assert response.status_code == 422


def test_duplicate_project_key_returns_409(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)

    first_response = create_project(client, headers, key="DUP")
    assert first_response.status_code == 201

    second_response = create_project(
        client,
        headers,
        name="Another Project",
        key="DUP",
    )

    assert second_response.status_code == 409
    assert second_response.json()["detail"] == "Project with this key already exists"


# Read


def test_project_can_be_retrieved(client, manager_user, qa_user):
    manager_headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    qa_headers = auth_headers(client, "qa@testlab.com", DEFAULT_PASSWORD)

    create_response = create_project(client, manager_headers, key="GET")
    assert create_response.status_code == 201

    project_id = create_response.json()["id"]

    response = client.get(
        f"/api/v1/projects/{project_id}",
        headers=qa_headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == project_id
    assert data["key"] == "GET"


def test_nonexistent_project_returns_404(client, qa_user):
    headers = auth_headers(client, "qa@testlab.com", DEFAULT_PASSWORD)

    response = client.get(
        "/api/v1/projects/999999",
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Project not found"


def test_invalid_project_id_returns_422(client, qa_user):
    headers = auth_headers(client, "qa@testlab.com", DEFAULT_PASSWORD)

    response = client.get(
        "/api/v1/projects/abc",
        headers=headers,
    )

    assert response.status_code == 422


def test_project_list_works(client, manager_user, qa_user):
    manager_headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    qa_headers = auth_headers(client, "qa@testlab.com", DEFAULT_PASSWORD)

    create_project(client, manager_headers, key="LST1", name="First Project")
    create_project(client, manager_headers, key="LST2", name="Second Project")

    response = client.get(
        "/api/v1/projects",
        headers=qa_headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] >= 2
    assert isinstance(data["items"], list)


def test_project_pagination_works(client, manager_user, qa_user):
    manager_headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    qa_headers = auth_headers(client, "qa@testlab.com", DEFAULT_PASSWORD)

    for index in range(3):
        response = create_project(
            client,
            manager_headers,
            key=f"PRJ{index}",
            name=f"Pagination Project {index}",
        )
        assert response.status_code == 201

    first_page = client.get(
        "/api/v1/projects?page=1&page_size=2",
        headers=qa_headers,
    )

    assert first_page.status_code == 200

    first_data = first_page.json()

    assert first_data["page"] == 1
    assert first_data["page_size"] == 2
    assert first_data["total"] == 3
    assert first_data["pages"] == 2
    assert len(first_data["items"]) == 2

    second_page = client.get(
        "/api/v1/projects?page=2&page_size=2",
        headers=qa_headers,
    )

    assert second_page.status_code == 200

    second_data = second_page.json()

    assert second_data["page"] == 2
    assert len(second_data["items"]) == 1


def test_project_search_works(client, manager_user, qa_user):
    manager_headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    qa_headers = auth_headers(client, "qa@testlab.com", DEFAULT_PASSWORD)

    create_project(
        client,
        manager_headers,
        key="SHOP",
        name="Shop API",
    )

    create_project(
        client,
        manager_headers,
        key="MOB",
        name="Mobile App",
    )

    response_by_name = client.get(
        "/api/v1/projects?search=shop",
        headers=qa_headers,
    )

    assert response_by_name.status_code == 200

    data_by_name = response_by_name.json()

    assert data_by_name["total"] == 1
    assert data_by_name["items"][0]["key"] == "SHOP"

    response_by_key = client.get(
        "/api/v1/projects?search=MOB",
        headers=qa_headers,
    )

    assert response_by_key.status_code == 200

    data_by_key = response_by_key.json()

    assert data_by_key["total"] == 1
    assert data_by_key["items"][0]["key"] == "MOB"

    response_empty = client.get(
        "/api/v1/projects?search=missing-project",
        headers=qa_headers,
    )

    assert response_empty.status_code == 200

    empty_data = response_empty.json()

    assert empty_data["total"] == 0
    assert empty_data["items"] == []


# Update


def test_manager_can_update_project(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)

    create_response = create_project(client, headers, key="UPD")
    assert create_response.status_code == 201

    project_id = create_response.json()["id"]

    response = client.patch(
        f"/api/v1/projects/{project_id}",
        json={
            "name": "Updated Project",
            "description": "Updated description",
            "is_active": False,
        },
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == project_id
    assert data["name"] == "Updated Project"
    assert data["description"] == "Updated description"
    assert data["is_active"] is False


def test_qa_cannot_update_project(client, manager_user, qa_user):
    manager_headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    qa_headers = auth_headers(client, "qa@testlab.com", DEFAULT_PASSWORD)

    create_response = create_project(client, manager_headers, key="UPDQA")
    assert create_response.status_code == 201

    project_id = create_response.json()["id"]

    response = client.patch(
        f"/api/v1/projects/{project_id}",
        json={"name": "Hacked Name"},
        headers=qa_headers,
    )

    assert response.status_code == 403


def test_update_nonexistent_project_returns_404(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)

    response = client.patch(
        "/api/v1/projects/999999",
        json={"name": "No Project"},
        headers=headers,
    )

    assert response.status_code == 404


def test_update_forbidden_fields_returns_422(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)

    create_response = create_project(client, headers, key="FORB")
    assert create_response.status_code == 201

    project_id = create_response.json()["id"]

    response = client.patch(
        f"/api/v1/projects/{project_id}",
        json={
            "owner_id": 999,
        },
        headers=headers,
    )

    assert response.status_code == 422

    response_key = client.patch(
        f"/api/v1/projects/{project_id}",
        json={
            "key": "NEWKEY",
        },
        headers=headers,
    )

    assert response_key.status_code == 422


# Delete


def test_manager_can_delete_project(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)

    create_response = create_project(client, headers, key="DEL")
    assert create_response.status_code == 201

    project_id = create_response.json()["id"]

    delete_response = client.delete(
        f"/api/v1/projects/{project_id}",
        headers=headers,
    )

    assert delete_response.status_code == 204

    get_response = client.get(
        f"/api/v1/projects/{project_id}",
        headers=headers,
    )

    assert get_response.status_code == 404


def test_qa_cannot_delete_project(client, manager_user, qa_user):
    manager_headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    qa_headers = auth_headers(client, "qa@testlab.com", DEFAULT_PASSWORD)

    create_response = create_project(client, manager_headers, key="DELQA")
    assert create_response.status_code == 201

    project_id = create_response.json()["id"]

    response = client.delete(
        f"/api/v1/projects/{project_id}",
        headers=qa_headers,
    )

    assert response.status_code == 403


def test_delete_nonexistent_project_returns_404(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)

    response = client.delete(
        "/api/v1/projects/999999",
        headers=headers,
    )

    assert response.status_code == 404