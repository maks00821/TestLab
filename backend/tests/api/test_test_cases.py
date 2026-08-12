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


def create_project_for_tests(client, headers: dict, key: str = "TSTPRJ") -> int:
    payload = {
        "name": "Test Project",
        "key": key,
        "description": "Project for TC tests",
    }
    response = client.post("/api/v1/projects", json=payload, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()["id"]


def tc_payload(project_id: int, **kwargs) -> dict:
    base = {
        "project_id": project_id,
        "title": "Test Login",
        "priority": "HIGH",
        "expected_result": "Login successful",
    }
    base.update(kwargs)
    return base


def create_test_case(client, headers: dict, project_id: int, **kwargs):
    return client.post(
        "/api/v1/test-cases",
        json=tc_payload(project_id, **kwargs),
        headers=headers,
    )


# --- CREATE ---


def test_admin_can_create_test_case(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    project_id = create_project_for_tests(client, headers, "TCADM")

    response = create_test_case(client, headers, project_id)

    assert response.status_code == 201
    assert response.json()["author_id"] == admin_user.id


def test_manager_can_create_test_case(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    project_id = create_project_for_tests(client, headers, "TCMGR")

    response = create_test_case(client, headers, project_id)
    assert response.status_code == 201


def test_qa_can_create_test_case(client, qa_user, manager_user):
    manager_headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    qa_headers = auth_headers(client, "qa@testlab.com", DEFAULT_PASSWORD)
    project_id = create_project_for_tests(client, manager_headers, "TCQA")

    response = create_test_case(client, qa_headers, project_id)
    assert response.status_code == 201


def test_viewer_cannot_create_test_case(client, viewer_user, manager_user):
    manager_headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    viewer_headers = auth_headers(client, "viewer@testlab.com", DEFAULT_PASSWORD)
    project_id = create_project_for_tests(client, manager_headers, "TCVWR")

    response = create_test_case(client, viewer_headers, project_id)
    assert response.status_code == 403


def test_unauthenticated_cannot_create_test_case(client, manager_user):
    manager_headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    project_id = create_project_for_tests(client, manager_headers, "TCUNAUTH")

    response = client.post(
        "/api/v1/test-cases",
        json=tc_payload(project_id),
    )
    assert response.status_code == 401


def test_create_with_nonexistent_project_returns_404(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)

    response = client.post(
        "/api/v1/test-cases",
        json=tc_payload(999999),
        headers=headers,
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Project not found"


def test_create_invalid_payload_returns_422(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    project_id = create_project_for_tests(client, headers, "TCINV")

    response = client.post(
        "/api/v1/test-cases",
        json={"project_id": project_id, "title": "Missing expected result"},
        headers=headers,
    )
    assert response.status_code == 422


# --- READ ---


def test_authenticated_user_can_retrieve_test_case(client, manager_user, viewer_user):
    manager_headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    viewer_headers = auth_headers(client, "viewer@testlab.com", DEFAULT_PASSWORD)
    project_id = create_project_for_tests(client, manager_headers, "TCGET")

    create_resp = create_test_case(client, manager_headers, project_id)
    tc_id = create_resp.json()["id"]

    response = client.get(f"/api/v1/test-cases/{tc_id}", headers=viewer_headers)
    assert response.status_code == 200
    assert response.json()["id"] == tc_id


def test_list_test_cases_works(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    project_id = create_project_for_tests(client, headers, "TCLST")

    create_test_case(client, headers, project_id, title="TC 1")
    create_test_case(client, headers, project_id, title="TC 2")

    response = client.get("/api/v1/test-cases", headers=headers)
    assert response.status_code == 200
    assert response.json()["total"] >= 2


def test_pagination_works(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    project_id = create_project_for_tests(client, headers, "TCPAG")

    for i in range(3):
        create_test_case(client, headers, project_id, title=f"Pag TC {i}")

    response = client.get(
        "/api/v1/test-cases?page=1&page_size=2", headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["page"] == 1
    assert data["page_size"] == 2
    assert len(data["items"]) == 2


def test_filtering_by_project_works(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    p1 = create_project_for_tests(client, headers, "TCFP1")
    p2 = create_project_for_tests(client, headers, "TCFP2")

    create_test_case(client, headers, p1, title="P1 TC")
    create_test_case(client, headers, p2, title="P2 TC")

    response = client.get(f"/api/v1/test-cases?project_id={p1}", headers=headers)
    assert response.status_code == 200
    items = response.json()["items"]
    assert all(item["project_id"] == p1 for item in items)


def test_filtering_by_status_works(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, headers, "TCFST")

    create_test_case(client, headers, p, title="Active TC", status="ACTIVE")
    create_test_case(client, headers, p, title="Draft TC", status="DRAFT")

    response = client.get("/api/v1/test-cases?status=DRAFT", headers=headers)
    assert response.status_code == 200
    items = response.json()["items"]
    assert all(item["status"] == "DRAFT" for item in items)


def test_filtering_by_priority_works(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, headers, "TCFPR")

    create_test_case(client, headers, p, title="High TC", priority="HIGH")
    create_test_case(client, headers, p, title="Low TC", priority="LOW")

    response = client.get("/api/v1/test-cases?priority=LOW", headers=headers)
    assert response.status_code == 200
    items = response.json()["items"]
    assert all(item["priority"] == "LOW" for item in items)


def test_search_by_title_works(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, headers, "TCSRCH")

    create_test_case(client, headers, p, title="Unique Searchable Title XYZ")
    create_test_case(client, headers, p, title="Another Title")

    response = client.get("/api/v1/test-cases?search=XYZ", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert "XYZ" in data["items"][0]["title"]


def test_nonexistent_test_case_returns_404(client, viewer_user):
    headers = auth_headers(client, "viewer@testlab.com", DEFAULT_PASSWORD)
    response = client.get("/api/v1/test-cases/999999", headers=headers)
    assert response.status_code == 404


# --- UPDATE ---


def test_admin_can_update(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    p = create_project_for_tests(client, headers, "TCUADM")
    tc_id = create_test_case(client, headers, p).json()["id"]

    response = client.patch(
        f"/api/v1/test-cases/{tc_id}",
        json={"title": "Updated Title"},
        headers=headers,
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Updated Title"


def test_manager_can_update(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, headers, "TCUMGR")
    tc_id = create_test_case(client, headers, p).json()["id"]

    response = client.patch(
        f"/api/v1/test-cases/{tc_id}",
        json={"status": "DEPRECATED"},
        headers=headers,
    )
    assert response.status_code == 200


def test_qa_can_update(client, manager_user, qa_user):
    manager_headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    qa_headers = auth_headers(client, "qa@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, manager_headers, "TCUQA")
    tc_id = create_test_case(client, manager_headers, p).json()["id"]

    response = client.patch(
        f"/api/v1/test-cases/{tc_id}",
        json={"priority": "CRITICAL"},
        headers=qa_headers,
    )
    assert response.status_code == 200


def test_viewer_cannot_update(client, manager_user, viewer_user):
    manager_headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    viewer_headers = auth_headers(client, "viewer@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, manager_headers, "TCUVWR")
    tc_id = create_test_case(client, manager_headers, p).json()["id"]

    response = client.patch(
        f"/api/v1/test-cases/{tc_id}",
        json={"title": "Hacked"},
        headers=viewer_headers,
    )
    assert response.status_code == 403


def test_invalid_update_returns_422(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, headers, "TCUINV")
    tc_id = create_test_case(client, headers, p).json()["id"]

    response = client.patch(
        f"/api/v1/test-cases/{tc_id}",
        json={"title": "   "},
        headers=headers,
    )
    assert response.status_code == 422


# --- DELETE ---


def test_admin_can_delete(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    p = create_project_for_tests(client, headers, "TCDADM")
    tc_id = create_test_case(client, headers, p).json()["id"]

    response = client.delete(f"/api/v1/test-cases/{tc_id}", headers=headers)
    assert response.status_code == 204


def test_manager_can_delete(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, headers, "TCDMGR")
    tc_id = create_test_case(client, headers, p).json()["id"]

    response = client.delete(f"/api/v1/test-cases/{tc_id}", headers=headers)
    assert response.status_code == 204


def test_qa_cannot_delete(client, manager_user, qa_user):
    manager_headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    qa_headers = auth_headers(client, "qa@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, manager_headers, "TCDQA")
    tc_id = create_test_case(client, manager_headers, p).json()["id"]

    response = client.delete(f"/api/v1/test-cases/{tc_id}", headers=qa_headers)
    assert response.status_code == 403


def test_viewer_cannot_delete(client, manager_user, viewer_user):
    manager_headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    viewer_headers = auth_headers(client, "viewer@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, manager_headers, "TCDVWR")
    tc_id = create_test_case(client, manager_headers, p).json()["id"]

    response = client.delete(f"/api/v1/test-cases/{tc_id}", headers=viewer_headers)
    assert response.status_code == 403


def test_delete_nonexistent_returns_404(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    response = client.delete("/api/v1/test-cases/999999", headers=headers)
    assert response.status_code == 404