import pytest

DEFAULT_PASSWORD = "Password123!"
ADMIN_PASSWORD = "Admin123!"


def auth_headers(client, email: str, password: str) -> dict:
    response = client.post(
        "/api/v1/auth/login", json={"email": email, "password": password}
    )
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def create_project(client, headers: dict, key: str) -> int:
    response = client.post(
        "/api/v1/projects",
        json={"name": f"Bug Project {key}", "key": key},
        headers=headers,
    )
    assert response.status_code == 201
    return response.json()["id"]


def create_test_case(client, headers: dict, project_id: int) -> int:
    response = client.post(
        "/api/v1/test-cases",
        json={
            "project_id": project_id,
            "title": "Bug TC",
            "priority": "HIGH",
            "expected_result": "Pass",
        },
        headers=headers,
    )
    assert response.status_code == 201
    return response.json()["id"]


def create_test_run(client, headers: dict, project_id: int) -> int:
    response = client.post(
        "/api/v1/test-runs",
        json={"project_id": project_id, "name": "Bug TR"},
        headers=headers,
    )
    assert response.status_code == 201
    return response.json()["id"]


def bug_payload(project_id: int, **kwargs) -> dict:
    base = {
        "project_id": project_id,
        "title": "Default Bug",
        "priority": "MEDIUM",
        "severity": "MINOR",
    }
    base.update(kwargs)
    return base


# --- 1-2. AUTH ---
def test_unauthenticated_returns_401(client):
    assert client.get("/api/v1/bugs").status_code == 401


def test_authenticated_can_list(client, admin_user):
    headers = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    assert client.get("/api/v1/bugs", headers=headers).status_code == 200


# --- 3-6. CREATE RBAC ---
def test_create_rbac(client, admin_user, manager_user, qa_user, viewer_user):
    admin_h = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    mgr_h = auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)
    qa_h = auth_headers(client, "qa@testlab.com", DEFAULT_PASSWORD)
    viewer_h = auth_headers(client, "viewer@testlab.com", DEFAULT_PASSWORD)

    p_admin = create_project(client, admin_h, "BCRB1")
    p_mgr = create_project(client, admin_h, "BCRB2")
    p_qa = create_project(client, admin_h, "BCRB3")
    p_vwr = create_project(client, admin_h, "BCRB4")

    assert client.post("/api/v1/bugs", json=bug_payload(p_admin), headers=admin_h).status_code == 201
    assert client.post("/api/v1/bugs", json=bug_payload(p_mgr), headers=mgr_h).status_code == 201
    assert client.post("/api/v1/bugs", json=bug_payload(p_qa), headers=qa_h).status_code == 201
    assert client.post("/api/v1/bugs", json=bug_payload(p_vwr), headers=viewer_h).status_code == 403


# --- 7-10. READ RBAC ---
def test_read_rbac(client, admin_user, manager_user, qa_user, viewer_user):
    admin_h = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    p = create_project(client, admin_h, "BREAD")
    bug_id = client.post("/api/v1/bugs", json=bug_payload(p), headers=admin_h).json()["id"]

    for email, pwd in [
        ("admin@testlab.com", ADMIN_PASSWORD),
        ("manager@testlab.com", DEFAULT_PASSWORD),
        ("qa@testlab.com", DEFAULT_PASSWORD),
        ("viewer@testlab.com", DEFAULT_PASSWORD),
    ]:
        h = auth_headers(client, email, pwd)
        assert client.get(f"/api/v1/bugs/{bug_id}", headers=h).status_code == 200


# --- 11-14. VALIDATION ---
def test_validation(client, admin_user):
    h = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    p = create_project(client, h, "BVAL")

    assert client.post("/api/v1/bugs", json=bug_payload(p, title="x" * 201), headers=h).status_code == 422
    assert client.post("/api/v1/bugs", json=bug_payload(p, title="   "), headers=h).status_code == 422
    assert client.post("/api/v1/bugs", json=bug_payload(p, priority="INVALID"), headers=h).status_code == 422
    assert client.post("/api/v1/bugs", json=bug_payload(p, severity="INVALID"), headers=h).status_code == 422


# --- 15-18. NONEXISTENT RELATIONS ---
def test_nonexistent_relations(client, admin_user):
    h = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    p = create_project(client, h, "BNREL")

    assert client.post("/api/v1/bugs", json=bug_payload(99999), headers=h).status_code == 404
    assert client.post("/api/v1/bugs", json=bug_payload(p, test_case_id=99999), headers=h).status_code == 404
    assert client.post("/api/v1/bugs", json=bug_payload(p, test_run_id=99999), headers=h).status_code == 404
    assert client.post("/api/v1/bugs", json=bug_payload(p, assignee_id=99999), headers=h).status_code == 404


# --- 19-21. RELATIONSHIP VALIDATION ---
def test_relationship_validation(client, admin_user):
    h = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    p1 = create_project(client, h, "BRL1")
    p2 = create_project(client, h, "BRL2")

    tc1 = create_test_case(client, h, p1)
    tr2 = create_test_run(client, h, p2)

    assert client.post("/api/v1/bugs", json=bug_payload(p2, test_case_id=tc1), headers=h).status_code == 400
    assert client.post("/api/v1/bugs", json=bug_payload(p1, test_run_id=tr2), headers=h).status_code == 400
    assert client.post("/api/v1/bugs", json=bug_payload(p1, test_case_id=tc1, test_run_id=tr2),
                       headers=h).status_code == 400


# --- 22-25. UPDATE RBAC ---
def test_update_rbac(client, admin_user, manager_user, qa_user, viewer_user):
    admin_h = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    p = create_project(client, admin_h, "BUPD")
    bug_id = client.post("/api/v1/bugs", json=bug_payload(p), headers=admin_h).json()["id"]

    assert client.patch(f"/api/v1/bugs/{bug_id}", json={"title": "A"}, headers=admin_h).status_code == 200
    assert client.patch(f"/api/v1/bugs/{bug_id}", json={"title": "M"},
                        headers=auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)).status_code == 200
    assert client.patch(f"/api/v1/bugs/{bug_id}", json={"title": "Q"},
                        headers=auth_headers(client, "qa@testlab.com", DEFAULT_PASSWORD)).status_code == 200
    assert client.patch(f"/api/v1/bugs/{bug_id}", json={"title": "V"},
                        headers=auth_headers(client, "viewer@testlab.com", DEFAULT_PASSWORD)).status_code == 403


# --- 26-29. DELETE RBAC ---
def test_delete_rbac(client, admin_user, manager_user, qa_user, viewer_user):
    admin_h = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)

    b1 = client.post("/api/v1/bugs", json=bug_payload(create_project(client, admin_h, "BDL1")), headers=admin_h).json()[
        "id"]
    assert client.delete(f"/api/v1/bugs/{b1}", headers=admin_h).status_code == 204

    b2 = client.post("/api/v1/bugs", json=bug_payload(create_project(client, admin_h, "BDL2")), headers=admin_h).json()[
        "id"]
    assert client.delete(f"/api/v1/bugs/{b2}",
                         headers=auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)).status_code == 204

    b3 = client.post("/api/v1/bugs", json=bug_payload(create_project(client, admin_h, "BDL3")), headers=admin_h).json()[
        "id"]
    assert client.delete(f"/api/v1/bugs/{b3}",
                         headers=auth_headers(client, "qa@testlab.com", DEFAULT_PASSWORD)).status_code == 403

    b4 = client.post("/api/v1/bugs", json=bug_payload(create_project(client, admin_h, "BDL4")), headers=admin_h).json()[
        "id"]
    assert client.delete(f"/api/v1/bugs/{b4}",
                         headers=auth_headers(client, "viewer@testlab.com", DEFAULT_PASSWORD)).status_code == 403


# --- 30-34. STATUS TRANSITIONS ---
def test_status_transitions(client, admin_user):
    h = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    p = create_project(client, h, "BST")

    b1 = client.post("/api/v1/bugs", json=bug_payload(p), headers=h).json()["id"]
    assert client.patch(f"/api/v1/bugs/{b1}/status", json={"status": "IN_PROGRESS"}, headers=h).status_code == 200

    b2 = client.post("/api/v1/bugs", json=bug_payload(p), headers=h).json()["id"]
    client.patch(f"/api/v1/bugs/{b2}/status", json={"status": "IN_PROGRESS"}, headers=h)
    assert client.patch(f"/api/v1/bugs/{b2}/status", json={"status": "RESOLVED"}, headers=h).status_code == 200

    b3 = client.post("/api/v1/bugs", json=bug_payload(p), headers=h).json()["id"]
    client.patch(f"/api/v1/bugs/{b3}/status", json={"status": "IN_PROGRESS"}, headers=h)
    client.patch(f"/api/v1/bugs/{b3}/status", json={"status": "RESOLVED"}, headers=h)
    assert client.patch(f"/api/v1/bugs/{b3}/status", json={"status": "CLOSED"}, headers=h).status_code == 200

    b4 = client.post("/api/v1/bugs", json=bug_payload(p), headers=h).json()["id"]
    client.patch(f"/api/v1/bugs/{b4}/status", json={"status": "IN_PROGRESS"}, headers=h)
    client.patch(f"/api/v1/bugs/{b4}/status", json={"status": "RESOLVED"}, headers=h)
    client.patch(f"/api/v1/bugs/{b4}/status", json={"status": "CLOSED"}, headers=h)
    assert client.patch(f"/api/v1/bugs/{b4}/status", json={"status": "REOPENED"}, headers=h).status_code == 200

    # Invalid
    b5 = client.post("/api/v1/bugs", json=bug_payload(p), headers=h).json()["id"]
    assert client.patch(f"/api/v1/bugs/{b5}/status", json={"status": "CLOSED"}, headers=h).status_code == 400


# --- 35-38. ASSIGNMENT RBAC ---
def test_assignment_rbac(client, admin_user, manager_user, qa_user, viewer_user):
    admin_h = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    p = create_project(client, admin_h, "BASGN")
    bug_id = client.post("/api/v1/bugs", json=bug_payload(p), headers=admin_h).json()["id"]

    assert client.patch(f"/api/v1/bugs/{bug_id}/assignee", json={"assignee_id": admin_user.id},
                        headers=admin_h).status_code == 200
    assert client.patch(f"/api/v1/bugs/{bug_id}/assignee", json={"assignee_id": admin_user.id},
                        headers=auth_headers(client, "manager@testlab.com", DEFAULT_PASSWORD)).status_code == 200
    assert client.patch(f"/api/v1/bugs/{bug_id}/assignee", json={"assignee_id": admin_user.id},
                        headers=auth_headers(client, "qa@testlab.com", DEFAULT_PASSWORD)).status_code == 200
    assert client.patch(f"/api/v1/bugs/{bug_id}/assignee", json={"assignee_id": admin_user.id},
                        headers=auth_headers(client, "viewer@testlab.com", DEFAULT_PASSWORD)).status_code == 403


# --- 39-46. LIST / FILTERS ---
def test_list_and_filters(client, admin_user, manager_user):
    h = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    p1 = create_project(client, h, "BLST1")
    p2 = create_project(client, h, "BLST2")

    mgr_id = manager_user.id

    client.post("/api/v1/bugs",
                json=bug_payload(p1, title="Login issue", priority="HIGH", severity="MAJOR", assignee_id=mgr_id),
                headers=h)
    client.post("/api/v1/bugs", json=bug_payload(p1, title="UI glitch", priority="LOW", severity="TRIVIAL"), headers=h)
    client.post("/api/v1/bugs", json=bug_payload(p2, title="API timeout", priority="CRITICAL", severity="CRITICAL"),
                headers=h)

    res = client.get("/api/v1/bugs", headers=h).json()
    assert res["total"] >= 3

    res_pag = client.get("/api/v1/bugs?page=1&page_size=2", headers=h).json()
    assert len(res_pag["items"]) == 2

    res_srch = client.get("/api/v1/bugs?search=Login", headers=h).json()
    assert res_srch["total"] == 1

    assert client.get(f"/api/v1/bugs?project_id={p1}", headers=h).json()["total"] == 2
    assert client.get("/api/v1/bugs?status=OPEN", headers=h).json()["total"] >= 3
    assert client.get("/api/v1/bugs?priority=HIGH", headers=h).json()["total"] == 1
    assert client.get("/api/v1/bugs?severity=TRIVIAL", headers=h).json()["total"] == 1
    assert client.get(f"/api/v1/bugs?assignee_id={mgr_id}", headers=h).json()["total"] == 1


# --- 47-49. NOT FOUND ---
def test_not_found(client, admin_user):
    h = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    assert client.get("/api/v1/bugs/99999", headers=h).status_code == 404
    assert client.patch("/api/v1/bugs/99999", json={"title": "X"}, headers=h).status_code == 404
    assert client.delete("/api/v1/bugs/99999", headers=h).status_code == 404
