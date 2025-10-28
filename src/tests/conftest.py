"""
Pytest fixtures for testing
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src.core.database import Base, get_db
from src.main import app


# Use in-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture
def db_session():
    """
    Create a fresh database session for each test

    Usage:
        def test_something(db_session):
            user = User(email="test@example.com")
            db_session.add(user)
            db_session.commit()
    """
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db_session):
    """
    Create a test client for API testing

    Usage:
        def test_api(client):
            response = client.get("/health")
            assert response.status_code == 200
    """
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def auth_headers(client, db_session):
    """
    Create authenticated headers for testing protected endpoints

    Usage:
        def test_protected_route(client, auth_headers):
            response = client.get("/portfolio/summary", headers=auth_headers)
            assert response.status_code == 200
    """
    # Create a test user
    from src.services.auth_service import auth_service
    from src.schemas.auth import UserRegister

    user_data = UserRegister(
        email="test@example.com",
        password="testpassword123",
        first_name="Test",
        last_name="User"
    )

    auth_service.register(db_session, user_data)

    # Login to get token
    response = client.post("/auth/login", json={
        "email": "test@example.com",
        "password": "testpassword123"
    })

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}
