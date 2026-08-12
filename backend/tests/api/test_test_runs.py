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


def create_project_for_tests(client, headers: dict, key: str = "TRPRJ") -> int:
    payload = {
        "name": "Test Run Project",
        "key": key,
        "description": "Project for TR tests",
    }
    response = client.post("/api/v1/projects", json=payload, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()["id"]


def create_test_case_for_tests(client, headers: dict, project_id: int, title: str = "TR TC") -> int:
    payload = {
        "project_id": project_id,
        "title": title,
        "priority": "HIGH",
        "expected_result": "Pass",
    }
    response = client.post("/api/v1/test-cases", json=payload, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()["id"]


def create_test_run(client, headers: dict, project_id: int, name: str = "Test Run") -> int:
    payload = {
        "project_id": project_id,
        "name": name,
    }
    response = client.post("/api/v1/test-runs", json=payload, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()["id"]


def tr_payload(project_id: int, **kwargs) -> dict:
    base = {"project_id": project_id, "name": "Default Run"}
    base.update(kwargs)
    return base


# --- AUTH ---


def test_unauthenticated_request(client):
    response = client.get("/api/v1/test-runs")
    assert response.status_code == 401


# --- RBAC: CREATE TEST RUN ---


def test_admin_can_create_test_run(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    project_id = create_project_for_tests(client, headers, "TRADM")
    response = client.post("/api/v1/test-runs", json=tr_payload(project_id), headers=headers)
    assert response.status_code == 201


def test_manager_can_create_test_run(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    project_id = create_project_for_tests(client, headers, "TRMGR")
    response = client.post("/api/v1/test-runs", json=tr_payload(project_id), headers=headers)
    assert response.status_code == 201


def test_qa_cannot_create_test_run(client, manager_user, qa_user):
    manager_headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    qa_headers = auth_headers(client, "qa@testlab.com", DEFAULT_PASSWORD)
    project_id = create_project_for_tests(client, manager_headers, "TRQA")
    response = client.post("/api/v1/test-runs", json=tr_payload(project_id), headers=qa_headers)
    assert response.status_code == 403


def test_viewer_cannot_create_test_run(client, manager_user, viewer_user):
    manager_headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    viewer_headers = auth_headers(client, "viewer@testlab.com", DEFAULT_PASSWORD)
    project_id = create_project_for_tests(client, manager_headers, "TRVWR")
    response = client.post("/api/v1/test-runs", json=tr_payload(project_id), headers=viewer_headers)
    assert response.status_code == 403


# --- READ ---


def test_admin_can_read(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    response = client.get("/api/v1/test-runs", headers=headers)
    assert response.status_code == 200


def test_manager_can_read(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    response = client.get("/api/v1/test-runs", headers=headers)
    assert response.status_code == 200


def test_qa_can_read(client, qa_user):
    headers = auth_headers(client, "qa@testlab.com", DEFAULT_PASSWORD)
    response = client.get("/api/v1/test-runs", headers=headers)
    assert response.status_code == 200


def test_viewer_can_read(client, viewer_user):
    headers = auth_headers(client, "viewer@testlab.com", DEFAULT_PASSWORD)
    response = client.get("/api/v1/test-runs", headers=headers)
    assert response.status_code == 200


# --- UPDATE ---


def test_admin_can_update(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    p = create_project_for_tests(client, headers, "TRUADM")
    tr_id = create_test_run(client, headers, p)
    response = client.patch(f"/api/v1/test-runs/{tr_id}", json={"name": "Updated"}, headers=headers)
    assert response.status_code == 200


def test_manager_can_update(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, headers, "TRUMGR")
    tr_id = create_test_run(client, headers, p)
    response = client.patch(f"/api/v1/test-runs/{tr_id}", json={"name": "Updated"}, headers=headers)
    assert response.status_code == 200


def test_qa_cannot_update_test_run(client, manager_user, qa_user):
    manager_headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    qa_headers = auth_headers(client, "qa@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, manager_headers, "TRUQA")
    tr_id = create_test_run(client, manager_headers, p)
    response = client.patch(f"/api/v1/test-runs/{tr_id}", json={"name": "Hacked"}, headers=qa_headers)
    assert response.status_code == 403


def test_viewer_cannot_update_test_run(client, manager_user, viewer_user):
    manager_headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    viewer_headers = auth_headers(client, "viewer@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, manager_headers, "TRUVWR")
    tr_id = create_test_run(client, manager_headers, p)
    response = client.patch(f"/api/v1/test-runs/{tr_id}", json={"name": "Hacked"}, headers=viewer_headers)
    assert response.status_code == 403


# --- DELETE ---


def test_admin_can_delete(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    p = create_project_for_tests(client, headers, "TRDADM")
    tr_id = create_test_run(client, headers, p)
    response = client.delete(f"/api/v1/test-runs/{tr_id}", headers=headers)
    assert response.status_code == 204


def test_manager_can_delete(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, headers, "TRDMGR")
    tr_id = create_test_run(client, headers, p)
    response = client.delete(f"/api/v1/test-runs/{tr_id}", headers=headers)
    assert response.status_code == 204


def test_qa_cannot_delete(client, manager_user, qa_user):
    manager_headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    qa_headers = auth_headers(client, "qa@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, manager_headers, "TRDQA")
    tr_id = create_test_run(client, manager_headers, p)
    response = client.delete(f"/api/v1/test-runs/{tr_id}", headers=qa_headers)
    assert response.status_code == 403


def test_viewer_cannot_delete(client, manager_user, viewer_user):
    manager_headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    viewer_headers = auth_headers(client, "viewer@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, manager_headers, "TRDVWR")
    tr_id = create_test_run(client, manager_headers, p)
    response = client.delete(f"/api/v1/test-runs/{tr_id}", headers=viewer_headers)
    assert response.status_code == 403


# --- VALIDATION ---


def test_missing_required_field_returns_422(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    response = client.post("/api/v1/test-runs", json={"description": "No name"}, headers=headers)
    assert response.status_code == 422


def test_invalid_field_returns_422(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    response = client.post("/api/v1/test-runs", json={"project_id": -1, "name": "Bad"}, headers=headers)
    assert response.status_code == 422


def test_nonexistent_project_returns_404(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    response = client.post("/api/v1/test-runs", json=tr_payload(999999), headers=headers)
    assert response.status_code == 404


def test_nonexistent_test_run_returns_404(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    response = client.patch("/api/v1/test-runs/999999", json={"name": "No"}, headers=headers)
    assert response.status_code == 404


def test_invalid_status_transition_returns_400(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, headers, "TRINV")
    tr_id = create_test_run(client, headers, p)

    # CREATED -> COMPLETED is invalid
    response = client.patch(f"/api/v1/test-runs/{tr_id}", json={"status": "COMPLETED"}, headers=headers)
    assert response.status_code == 400


# --- RESULTS ---


def test_create_test_run_result(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, headers, "TRRES")
    tc_id = create_test_case_for_tests(client, headers, p)
    tr_id = create_test_run(client, headers, p)

    response = client.post(
        f"/api/v1/test-runs/{tr_id}/results",
        json={"test_case_id": tc_id, "status": "PASSED"},
        headers=headers,
    )
    assert response.status_code == 201


def test_read_result(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, headers, "TRRREAD")
    tc_id = create_test_case_for_tests(client, headers, p)
    tr_id = create_test_run(client, headers, p)
    res = client.post(
        f"/api/v1/test-runs/{tr_id}/results",
        json={"test_case_id": tc_id},
        headers=headers,
    ).json()

    response = client.get(f"/api/v1/test-runs/{tr_id}/results/{res['id']}", headers=headers)
    assert response.status_code == 200


def test_update_result(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, headers, "TRRUPD")
    tc_id = create_test_case_for_tests(client, headers, p)
    tr_id = create_test_run(client, headers, p)
    res = client.post(
        f"/api/v1/test-runs/{tr_id}/results",
        json={"test_case_id": tc_id},
        headers=headers,
    ).json()

    response = client.patch(
        f"/api/v1/test-runs/{tr_id}/results/{res['id']}",
        json={"status": "FAILED"},
        headers=headers,
    )
    assert response.status_code == 200
    assert response.json()["status"] == "FAILED"


def test_delete_result(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, headers, "TRRDEL")
    tc_id = create_test_case_for_tests(client, headers, p)
    tr_id = create_test_run(client, headers, p)
    res = client.post(
        f"/api/v1/test-runs/{tr_id}/results",
        json={"test_case_id": tc_id},
        headers=headers,
    ).json()

    response = client.delete(f"/api/v1/test-runs/{tr_id}/results/{res['id']}", headers=headers)
    assert response.status_code == 204


def test_duplicate_test_case_result_returns_409(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, headers, "TRRDUP")
    tc_id = create_test_case_for_tests(client, headers, p)
    tr_id = create_test_run(client, headers, p)

    client.post(
        f"/api/v1/test-runs/{tr_id}/results",
        json={"test_case_id": tc_id},
        headers=headers,
    )

    response = client.post(
        f"/api/v1/test-runs/{tr_id}/results",
        json={"test_case_id": tc_id},
        headers=headers,
    )
    assert response.status_code == 409


def test_test_case_from_another_project_returns_400(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    p1 = create_project_for_tests(client, headers, "TRRP1")
    p2 = create_project_for_tests(client, headers, "TRRP2")
    tc_id = create_test_case_for_tests(client, headers, p1)
    tr_id = create_test_run(client, headers, p2)

    response = client.post(
        f"/api/v1/test-runs/{tr_id}/results",
        json={"test_case_id": tc_id},
        headers=headers,
    )
    assert response.status_code == 400


# --- LIST ---


def test_pagination_works(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, headers, "TRPAG")
    for i in range(3):
        create_test_run(client, headers, p, name=f"Run {i}")

    response = client.get("/api/v1/test-runs?page=1&page_size=2", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["page"] == 1
    assert data["page_size"] == 2
    assert len(data["items"]) == 2


def test_filtering_by_status_works(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, headers, "TRFST")
    tr_id = create_test_run(client, headers, p)
    client.patch(f"/api/v1/test-runs/{tr_id}", json={"status": "RUNNING"}, headers=headers)

    response = client.get("/api/v1/test-runs?status=RUNNING", headers=headers)
    assert response.status_code == 200
    items = response.json()["items"]
    assert all(item["status"] == "RUNNING" for item in items)


def test_filtering_by_project_works(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    p1 = create_project_for_tests(client, headers, "TRFP1")
    p2 = create_project_for_tests(client, headers, "TRFP2")
    create_test_run(client, headers, p1)
    create_test_run(client, headers, p2)

    response = client.get(f"/api/v1/test-runs?project_id={p1}", headers=headers)
    assert response.status_code == 200
    items = response.json()["items"]
    assert all(item["project_id"] == p1 for item in items)


def test_search_works(client, manager_user):
    headers = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    p = create_project_for_tests(client, headers, "TRSRCH")
    create_test_run(client, headers, p, name="Unique Searchable Run XYZ")

    response = client.get("/api/v1/test-runs?search=XYZ", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert "XYZ" in data["items"][0]["name"]