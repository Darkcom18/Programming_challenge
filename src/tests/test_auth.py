"""
Tests for authentication endpoints
"""
import pytest
from fastapi import status


def test_register_user(client):
    """Test user registration"""
    response = client.post("/auth/register", json={
        "email": "newuser@example.com",
        "password": "securepassword123",
        "first_name": "John",
        "last_name": "Doe"
    })

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["email"] == "newuser@example.com"
    assert data["first_name"] == "John"
    assert "hashed_password" not in data  # Password should not be returned


def test_register_duplicate_email(client, db_session):
    """Test registration with duplicate email fails"""
    from src.services.auth_service import auth_service
    from src.schemas.auth import UserRegister

    # Create first user
    user_data = UserRegister(
        email="duplicate@example.com",
        password="password123",
        first_name="First",
        last_name="User"
    )
    auth_service.register(db_session, user_data)

    # Try to register again with same email
    response = client.post("/auth/register", json={
        "email": "duplicate@example.com",
        "password": "password456",
        "first_name": "Second",
        "last_name": "User"
    })

    assert response.status_code == status.HTTP_409_CONFLICT


def test_login_success(client, db_session):
    """Test successful login"""
    from src.services.auth_service import auth_service
    from src.schemas.auth import UserRegister

    # Create user
    user_data = UserRegister(
        email="login@example.com",
        password="mypassword123",
        first_name="Test",
        last_name="User"
    )
    auth_service.register(db_session, user_data)

    # Login
    response = client.post("/auth/login", json={
        "email": "login@example.com",
        "password": "mypassword123"
    })

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client, db_session):
    """Test login with wrong password fails"""
    from src.services.auth_service import auth_service
    from src.schemas.auth import UserRegister

    # Create user
    user_data = UserRegister(
        email="wrongpass@example.com",
        password="correctpassword",
        first_name="Test",
        last_name="User"
    )
    auth_service.register(db_session, user_data)

    # Try to login with wrong password
    response = client.post("/auth/login", json={
        "email": "wrongpass@example.com",
        "password": "wrongpassword"
    })

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_get_current_user(client, auth_headers):
    """Test getting current user profile"""
    response = client.get("/auth/me", headers=auth_headers)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["first_name"] == "Test"


def test_get_current_user_unauthorized(client):
    """Test accessing protected route without auth fails"""
    response = client.get("/auth/me")

    assert response.status_code == status.HTTP_403_FORBIDDEN
