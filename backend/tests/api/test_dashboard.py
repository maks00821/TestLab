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
        json={"name": f"Dashboard Project {key}", "key": key},
        headers=headers,
    )
    assert response.status_code == 201
    return response.json()["id"]


def create_test_case(client, headers: dict, project_id: int, status: str = "ACTIVE") -> int:
    response = client.post(
        "/api/v1/test-cases",
        json={
            "project_id": project_id,
            "title": f"TC {status}",
            "priority": "HIGH",
            "status": status,
            "expected_result": "Pass",
        },
        headers=headers,
    )
    assert response.status_code == 201
    return response.json()["id"]


def create_test_run(client, headers: dict, project_id: int, status: str = "CREATED") -> int:
    response = client.post(
        "/api/v1/test-runs",
        json={"project_id": project_id, "name": f"TR {status}"},
        headers=headers,
    )
    assert response.status_code == 201
    tr_id = response.json()["id"]

    if status != "CREATED":
        client.patch(
            f"/api/v1/test-runs/{tr_id}",
            json={"status": status},
            headers=headers,
        )

    return tr_id


def create_bug(
    client,
    headers: dict,
    project_id: int,
    status: str = "OPEN",
    severity: str = "MINOR",
    priority: str = "MEDIUM",
) -> int:
    response = client.post(
        "/api/v1/bugs",
        json={
            "project_id": project_id,
            "title": f"Bug {status}",
            "priority": priority,
            "severity": severity,
        },
        headers=headers,
    )
    assert response.status_code == 201
    bug_id = response.json()["id"]

    if status != "OPEN":
        client.patch(
            f"/api/v1/bugs/{bug_id}/status",
            json={"status": status},
            headers=headers,
        )

    return bug_id


# --- 1. AUTHENTICATION ---
def test_unauthenticated_request(client):
    response = client.get("/api/v1/dashboard")
    assert response.status_code == 401


# --- 2-5. RBAC ---
def test_rbac_all_roles_can_access(client, admin_user, manager_user, qa_user, viewer_user):
    for email, pwd in [
        ("admin@testlab.com", ADMIN_PASSWORD),
        ("manager@testlab.com", DEFAULT_PASSWORD),
        ("qa@testlab.com", DEFAULT_PASSWORD),
        ("viewer@testlab.com", DEFAULT_PASSWORD),
    ]:
        h = auth_headers(client, email, pwd)
        response = client.get("/api/v1/dashboard", headers=h)
        assert response.status_code == 200


# --- 6-10. OVERALL DASHBOARD ---
def test_dashboard_returns_expected_fields(client, admin_user):
    h = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    response = client.get("/api/v1/dashboard", headers=h)

    assert response.status_code == 200
    data = response.json()

    assert "total_projects" in data
    assert "total_test_cases" in data
    assert "total_test_runs" in data
    assert "total_bugs" in data
    assert "test_cases" in data
    assert "test_runs" in data
    assert "test_run_results" in data
    assert "bugs" in data


# --- 11-13. PROJECT FILTERING ---
def test_project_filter_existing_project(client, admin_user):
    h = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    p = create_project(client, h, "DFILT")

    response = client.get(f"/api/v1/dashboard?project_id={p}", headers=h)
    assert response.status_code == 200


def test_project_filter_nonexistent_project(client, admin_user):
    h = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    response = client.get("/api/v1/dashboard?project_id=999999", headers=h)
    assert response.status_code == 404


def test_project_filter_invalid_project_id(client, admin_user):
    h = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    response = client.get("/api/v1/dashboard?project_id=abc", headers=h)
    assert response.status_code == 422


# --- 14-17. STATISTICS CORRECTNESS ---
def test_test_case_statistics(client, admin_user):
    h = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    p = create_project(client, h, "DTCSTAT")

    create_test_case(client, h, p, "ACTIVE")
    create_test_case(client, h, p, "DRAFT")
    create_test_case(client, h, p, "DEPRECATED")

    response = client.get(f"/api/v1/dashboard?project_id={p}", headers=h)
    assert response.status_code == 200

    data = response.json()
    tc_stats = data["test_cases"]

    assert tc_stats["total"] == 3
    assert tc_stats["active"] == 1
    assert tc_stats["draft"] == 1
    assert tc_stats["deprecated"] == 1


def test_test_run_statistics(client, admin_user):
    h = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    p = create_project(client, h, "DTRSTAT")

    create_test_run(client, h, p, "CREATED")
    tr2 = create_test_run(client, h, p, "CREATED")
    client.patch(f"/api/v1/test-runs/{tr2}", json={"status": "RUNNING"}, headers=h)

    response = client.get(f"/api/v1/dashboard?project_id={p}", headers=h)
    assert response.status_code == 200

    data = response.json()
    tr_stats = data["test_runs"]

    assert tr_stats["total"] == 2
    assert tr_stats["created"] == 1
    assert tr_stats["running"] == 1


def test_test_run_result_statistics(client, admin_user):
    h = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    p = create_project(client, h, "DTRRSTAT")

    tc1 = create_test_case(client, h, p)
    tc2 = create_test_case(client, h, p)
    tr = create_test_run(client, h, p)

    client.post(
        f"/api/v1/test-runs/{tr}/results",
        json={"test_case_id": tc1, "status": "PASSED"},
        headers=h,
    )
    client.post(
        f"/api/v1/test-runs/{tr}/results",
        json={"test_case_id": tc2, "status": "FAILED"},
        headers=h,
    )

    response = client.get(f"/api/v1/dashboard?project_id={p}", headers=h)
    assert response.status_code == 200

    data = response.json()
    trr_stats = data["test_run_results"]

    assert trr_stats["total"] == 2
    assert trr_stats["passed"] == 1
    assert trr_stats["failed"] == 1


def test_bug_statistics(client, admin_user):
    h = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    p = create_project(client, h, "DBGSTAT")

    create_bug(client, h, p, "OPEN", "MINOR", "LOW")
    create_bug(client, h, p, "IN_PROGRESS", "MAJOR", "HIGH")
    b3 = create_bug(client, h, p, "OPEN", "TRIVIAL", "MEDIUM")
    client.patch(f"/api/v1/bugs/{b3}/status", json={"status": "RESOLVED"}, headers=h)

    response = client.get(f"/api/v1/dashboard?project_id={p}", headers=h)
    assert response.status_code == 200

    data = response.json()
    bug_stats = data["bugs"]

    assert bug_stats["total"] == 3
    assert bug_stats["by_status"]["open"] == 1
    assert bug_stats["by_status"]["in_progress"] == 1
    assert bug_stats["by_status"]["resolved"] == 1

    assert bug_stats["by_severity"]["trivial"] == 1
    assert bug_stats["by_severity"]["minor"] == 1
    assert bug_stats["by_severity"]["major"] == 1

    assert bug_stats["by_priority"]["low"] == 1
    assert bug_stats["by_priority"]["medium"] == 1
    assert bug_stats["by_priority"]["high"] == 1


# --- 18. ISOLATION ---
def test_project_dashboard_isolation(client, admin_user):
    h = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)

    p1 = create_project(client, h, "DISO1")
    p2 = create_project(client, h, "DISO2")

    create_test_case(client, h, p1)
    create_test_case(client, h, p2)
    create_test_case(client, h, p2)

    response1 = client.get(f"/api/v1/dashboard?project_id={p1}", headers=h)
    response2 = client.get(f"/api/v1/dashboard?project_id={p2}", headers=h)

    assert response1.status_code == 200
    assert response2.status_code == 200

    data1 = response1.json()
    data2 = response2.json()

    assert data1["total_test_cases"] == 1
    assert data2["total_test_cases"] == 2


# --- 19. EMPTY DATA ---
def test_empty_dashboard_returns_zeros(client, admin_user):
    h = auth_headers(client, "admin@testlab.com", ADMIN_PASSWORD)
    p = create_project(client, h, "DEMPTY")

    response = client.get(f"/api/v1/dashboard?project_id={p}", headers=h)
    assert response.status_code == 200

    data = response.json()

    assert data["total_test_cases"] == 0
    assert data["total_test_runs"] == 0
    assert data["total_bugs"] == 0
    assert data["test_cases"]["total"] == 0
    assert data["test_runs"]["total"] == 0
    assert data["bugs"]["total"] == 0