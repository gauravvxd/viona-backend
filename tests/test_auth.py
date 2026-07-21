import os

os.environ.setdefault("DATABASE_URL", "sqlite:///./test.db")
os.environ.setdefault("SECRET_KEY", "test-secret-key")

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.db.database import Base, get_db
from app.main import app

engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def test_register_and_login():
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": "test@example.com", "password": "strongpass123", "full_name": "Test User"},
    )
    assert resp.status_code == 201
    assert resp.json()["email"] == "test@example.com"

    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "test@example.com", "password": "strongpass123"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert "access_token" in body
    assert "refresh_token" in body


def test_login_wrong_password():
    client.post(
        "/api/v1/auth/register",
        json={"email": "wrongpass@example.com", "password": "strongpass123"},
    )
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "wrongpass@example.com", "password": "nope"},
    )
    assert resp.status_code == 401


def test_get_profile_requires_auth():
    resp = client.get("/api/v1/users/me")
    assert resp.status_code in (401, 403)


def test_get_profile_with_token():
    client.post(
        "/api/v1/auth/register",
        json={"email": "profile@example.com", "password": "strongpass123"},
    )
    login = client.post(
        "/api/v1/auth/login",
        json={"email": "profile@example.com", "password": "strongpass123"},
    )
    token = login.json()["access_token"]
    resp = client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["email"] == "profile@example.com"
