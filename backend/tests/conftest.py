import os

os.environ["DATABASE_URL"] = "sqlite://"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.enums import UserRole
from app.core.security import hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.user import User


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autocommit=False,
        autoflush=False,
    )

    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture()
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture()
def admin_user(db_session):
    user = User(
        email="admin@testlab.com",
        name="Admin",
        hashed_password=hash_password("Admin123!"),
        role=UserRole.ADMIN.value,
        is_active=True,
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    return user
@pytest.fixture()
def create_user(db_session):
    def _create_user(
        email: str,
        role: UserRole,
        password: str = "Password123!",
        name: str | None = None,
        is_active: bool = True,
    ) -> User:
        user = User(
            email=email.strip().lower(),
            name=name or email.split("@")[0].capitalize(),
            hashed_password=hash_password(password),
            role=role.value,
            is_active=is_active,
        )

        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)

        return user

    return _create_user


@pytest.fixture()
def manager_user(create_user):
    return create_user(
        email="manager@testlab.com",
        role=UserRole.MANAGER,
        name="Manager",
    )


@pytest.fixture()
def qa_user(create_user):
    return create_user(
        email="qa@testlab.com",
        role=UserRole.QA,
        name="QA",
    )


@pytest.fixture()
def viewer_user(create_user):
    return create_user(
        email="viewer@testlab.com",
        role=UserRole.VIEWER,
        name="Viewer",
    )