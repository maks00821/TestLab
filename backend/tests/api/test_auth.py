def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_login_success(client, admin_user):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "admin@testlab.com",
            "password": "Admin123!",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["access_token"]
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == "admin@testlab.com"
    assert data["user"]["role"] == "ADMIN"
    assert data["user"]["is_active"] is True


def test_login_with_wrong_password(client, admin_user):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "admin@testlab.com",
            "password": "WrongPassword!",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_login_with_unknown_email(client, admin_user):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "unknown@testlab.com",
            "password": "Admin123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_login_inactive_user(client, admin_user, db_session):
    admin_user.is_active = False
    db_session.commit()

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "admin@testlab.com",
            "password": "Admin123!",
        },
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "User account is inactive"


def test_me_without_token(client):
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"


def test_me_with_invalid_token(client):
    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": "Bearer invalid-token",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid token"


def test_me_with_valid_token(client, admin_user):
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "admin@testlab.com",
            "password": "Admin123!",
        },
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["email"] == "admin@testlab.com"
    assert data["role"] == "ADMIN"
    assert data["is_active"] is True