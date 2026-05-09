"""
Tests for multi-user scenarios and user isolation
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import threading
import time  # noqa: F401
import os

from main import app
from core.database import Base
from api.deps import get_db

# Use environment variable for test database URL
SQLALCHEMY_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL", "postgresql://postgres:zoro@localhost:5432/vid2doc_test"
)

# Create test engine
engine = create_engine(SQLALCHEMY_DATABASE_URL, echo=False)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for testing"""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

# Disable rate limiting for tests
app.state.limiter.enabled = False

client = TestClient(app)


@pytest.fixture(scope="function", autouse=True)
def setup_database():
    """Create and drop tables for each test"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


class TestMultiUserScenarios:
    """Tests for multiple users operating concurrently"""

    def test_multiple_user_registration(self):
        """Test multiple users can register simultaneously"""
        users = [
            {
                "email": f"user{i}@example.com",
                "username": f"user{i}",
                "password": "password123",
            }
            for i in range(5)
        ]

        for user_data in users:
            response = client.post("/api/auth/register", json=user_data)
            assert response.status_code == 201
            data = response.json()
            assert data["email"] == user_data["email"]
            assert data["username"] == user_data["username"]

    def test_concurrent_logins(self):
        """Test multiple users can login concurrently"""
        # Register users first
        users = [
            {
                "email": f"user{i}@example.com",
                "username": f"user{i}",
                "password": "password123",
            }
            for i in range(3)
        ]

        for user_data in users:
            client.post("/api/auth/register", json=user_data)

        # Login concurrently
        def login_user(username):
            response = client.post(
                "/api/auth/login",
                data={"username": username, "password": "password123"},
            )
            assert response.status_code == 200
            assert "access_token" in response.json()
            assert "refresh_token" in response.json()

        threads = []
        for i in range(3):
            thread = threading.Thread(target=login_user, args=(f"user{i}",))
            threads.append(thread)
            thread.start()

        for thread in threads:
            thread.join()

    def test_user_tokens_are_unique(self):
        """Test that each user gets unique tokens"""
        # Register two users
        client.post(
            "/api/auth/register",
            json={
                "email": "user1@example.com",
                "username": "user1",
                "password": "password123",
            },
        )
        client.post(
            "/api/auth/register",
            json={
                "email": "user2@example.com",
                "username": "user2",
                "password": "password123",
            },
        )

        # Login both users
        response1 = client.post(
            "/api/auth/login", data={"username": "user1", "password": "password123"}
        )
        response2 = client.post(
            "/api/auth/login", data={"username": "user2", "password": "password123"}
        )

        token1 = response1.json()["access_token"]
        token2 = response2.json()["access_token"]

        # Tokens should be different
        assert token1 != token2

        # Each user should get their own info
        user1_info = client.get(
            "/api/auth/me", headers={"Authorization": f"Bearer {token1}"}
        ).json()
        user2_info = client.get(
            "/api/auth/me", headers={"Authorization": f"Bearer {token2}"}
        ).json()

        assert user1_info["username"] == "user1"
        assert user2_info["username"] == "user2"


class TestRefreshTokenFlow:
    """Tests for refresh token functionality"""

    def test_refresh_token_success(self):
        """Test successful token refresh"""
        # Register and login
        client.post(
            "/api/auth/register",
            json={
                "email": "test@example.com",
                "username": "testuser",
                "password": "password123",
            },
        )

        login_response = client.post(
            "/api/auth/login", data={"username": "testuser", "password": "password123"}
        )

        refresh_token = login_response.json()["refresh_token"]

        # Refresh token
        refresh_response = client.post(
            "/api/auth/refresh", json={"refresh_token": refresh_token}
        )

        assert refresh_response.status_code == 200
        data = refresh_response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    def test_refresh_with_invalid_token(self):
        """Test refresh with invalid token"""
        response = client.post(
            "/api/auth/refresh", json={"refresh_token": "invalid_token"}
        )

        assert response.status_code == 401
        assert "Invalid refresh token" in response.json()["detail"]

    def test_refresh_with_access_token_fails(self):
        """Test that using access token for refresh fails"""
        # Register and login
        client.post(
            "/api/auth/register",
            json={
                "email": "test@example.com",
                "username": "testuser",
                "password": "password123",
            },
        )

        login_response = client.post(
            "/api/auth/login", data={"username": "testuser", "password": "password123"}
        )

        access_token = login_response.json()["access_token"]

        # Try to refresh with access token (should fail)
        refresh_response = client.post(
            "/api/auth/refresh", json={"refresh_token": access_token}
        )

        assert refresh_response.status_code == 401
