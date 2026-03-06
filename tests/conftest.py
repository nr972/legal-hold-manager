"""Shared test fixtures for Legal Hold Manager."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from lhm_app.auth import hash_password
from lhm_app.database import Base, get_db
from lhm_app.main import app
from lhm_app.models import Custodian, User, UserRole

TEST_DB_URL = "sqlite://"  # in-memory

engine = create_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


def create_test_admin(db) -> User:
    user = User(
        email="admin@test.com",
        password_hash=hash_password("admin123"),
        role=UserRole.ADMIN,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def create_test_custodian(db) -> tuple[Custodian, User]:
    custodian = Custodian(
        first_name="Test",
        last_name="Custodian",
        email="custodian@test.com",
        department="Engineering",
        title="Engineer",
        data_sources="Email, Slack",
    )
    db.add(custodian)
    db.commit()
    db.refresh(custodian)

    user = User(
        email="custodian@test.com",
        password_hash=hash_password("custodian123"),
        role=UserRole.CUSTODIAN,
        custodian_id=custodian.id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return custodian, user


def get_admin_token(client: TestClient) -> str:
    resp = client.post("/auth/login", data={"username": "admin@test.com", "password": "admin123"})
    return resp.json()["access_token"]


def get_custodian_token(client: TestClient) -> str:
    resp = client.post(
        "/auth/login", data={"username": "custodian@test.com", "password": "custodian123"}
    )
    return resp.json()["access_token"]


@pytest.fixture()
def db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db):
    create_test_admin(db)
    return TestClient(app)


@pytest.fixture()
def admin_headers(client):
    token = get_admin_token(client)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def custodian_setup(db):
    """Create a custodian + user and return (custodian, user)."""
    return create_test_custodian(db)


@pytest.fixture()
def custodian_headers(db, client, custodian_setup):
    token = get_custodian_token(client)
    return {"Authorization": f"Bearer {token}"}
