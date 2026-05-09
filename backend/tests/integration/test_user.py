"""
Tests for user management endpoints
"""

import pytest
from datetime import datetime, timedelta  # noqa: F401
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os

from main import app
from core.database import Base
from api.deps import get_db
from models.job import Job, JobStatus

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


def create_test_user(
    username="testuser", email="test@example.com", password="testpassword123"
):
    """Helper function to create a test user and return access token"""
    # Register user
    client.post(
        "/api/auth/register",
        json={
            "email": email,
            "username": username,
            "password": password,
        },
    )

    # Login and get token
    login_response = client.post(
        "/api/auth/login",
        data={"username": username, "password": password},
    )
    return login_response.json()["access_token"]


class TestGetUserProfile:
    """Tests for GET /user/profile endpoint"""

    def test_get_profile_success(self):
        """Test successful profile retrieval"""
        token = create_test_user()

        response = client.get(
            "/api/user/profile", headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "testuser"
        assert data["email"] == "test@example.com"
        assert data["is_active"] is True
        assert "id" in data
        assert "created_at" in data

    def test_get_profile_no_token(self):
        """Test profile retrieval without authentication token"""
        response = client.get("/api/user/profile")

        assert response.status_code == 401

    def test_get_profile_invalid_token(self):
        """Test profile retrieval with invalid token"""
        response = client.get(
            "/api/user/profile", headers={"Authorization": "Bearer invalid_token_here"}
        )

        assert response.status_code == 401


class TestUpdateUserProfile:
    """Tests for PUT /user/profile endpoint"""

    def test_update_email_success(self):
        """Test successful email update"""
        token = create_test_user()

        response = client.put(
            "/api/user/profile",
            headers={"Authorization": f"Bearer {token}"},
            json={"email": "newemail@example.com"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "newemail@example.com"
        assert data["username"] == "testuser"  # Username unchanged

    def test_update_username_success(self):
        """Test successful username update"""
        token = create_test_user()

        response = client.put(
            "/api/user/profile",
            headers={"Authorization": f"Bearer {token}"},
            json={"username": "newusername"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "newusername"
        assert data["email"] == "test@example.com"  # Email unchanged

    def test_update_both_success(self):
        """Test successful update of both email and username"""
        token = create_test_user()

        response = client.put(
            "/api/user/profile",
            headers={"Authorization": f"Bearer {token}"},
            json={"email": "updated@example.com", "username": "updateduser"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "updated@example.com"
        assert data["username"] == "updateduser"

    def test_update_duplicate_email(self):
        """Test update with email that already exists"""
        # Create first user
        create_test_user(username="user1", email="user1@example.com")

        # Create second user
        token = create_test_user(username="user2", email="user2@example.com")

        # Try to update second user's email to first user's email
        response = client.put(
            "/api/user/profile",
            headers={"Authorization": f"Bearer {token}"},
            json={"email": "user1@example.com"},
        )

        assert response.status_code == 400
        assert "Email already registered" in response.json()["detail"]

    def test_update_duplicate_username(self):
        """Test update with username that already exists"""
        # Create first user
        create_test_user(username="user1", email="user1@example.com")

        # Create second user
        token = create_test_user(username="user2", email="user2@example.com")

        # Try to update second user's username to first user's username
        response = client.put(
            "/api/user/profile",
            headers={"Authorization": f"Bearer {token}"},
            json={"username": "user1"},
        )

        assert response.status_code == 400
        assert "Username already taken" in response.json()["detail"]

    def test_update_invalid_username_too_short(self):
        """Test update with username that's too short"""
        token = create_test_user()

        response = client.put(
            "/api/user/profile",
            headers={"Authorization": f"Bearer {token}"},
            json={"username": "ab"},  # Less than 3 characters
        )

        assert response.status_code == 422

    def test_update_invalid_username_too_long(self):
        """Test update with username that's too long"""
        token = create_test_user()

        response = client.put(
            "/api/user/profile",
            headers={"Authorization": f"Bearer {token}"},
            json={"username": "a" * 101},  # More than 100 characters
        )

        assert response.status_code == 422

    def test_update_no_token(self):
        """Test profile update without authentication token"""
        response = client.put("/api/user/profile", json={"email": "new@example.com"})

        assert response.status_code == 401

    def test_update_no_fields(self):
        """Test profile update with no fields provided"""
        token = create_test_user()

        response = client.put(
            "/api/user/profile", headers={"Authorization": f"Bearer {token}"}, json={}
        )

        assert response.status_code == 400
        assert "At least one field" in response.json()["detail"]


class TestGetUserStats:
    """Tests for GET /user/stats endpoint"""

    def test_get_stats_no_jobs(self):
        """Test statistics for user with no jobs"""
        token = create_test_user()

        response = client.get(
            "/api/user/stats", headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "testuser"
        assert data["email"] == "test@example.com"
        assert data["total_jobs"] == 0
        assert data["completed_jobs"] == 0
        assert data["failed_jobs"] == 0
        assert data["total_video_duration_minutes"] == 0.0
        assert data["account_age_days"] == 0  # Created today
        assert "user_id" in data
        assert "created_at" in data

    def test_get_stats_with_jobs(self):
        """Test statistics calculation with multiple jobs"""
        token = create_test_user()

        # Get user from database to create jobs
        db = next(override_get_db())
        from models.user import User

        user = db.query(User).filter(User.username == "testuser").first()

        # Create test jobs
        job1 = Job(
            user_id=user.id,
            youtube_url="https://youtube.com/watch?v=test1",
            status=JobStatus.COMPLETED,
            video_duration=120,  # 2 minutes
        )
        job2 = Job(
            user_id=user.id,
            youtube_url="https://youtube.com/watch?v=test2",
            status=JobStatus.COMPLETED,
            video_duration=180,  # 3 minutes
        )
        job3 = Job(
            user_id=user.id,
            youtube_url="https://youtube.com/watch?v=test3",
            status=JobStatus.FAILED,
            video_duration=240,  # 4 minutes
        )

        db.add_all([job1, job2, job3])
        db.commit()
        db.close()

        # Get stats
        response = client.get(
            "/api/user/stats", headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["total_jobs"] == 3
        assert data["completed_jobs"] == 2
        assert data["failed_jobs"] == 1
        assert data["total_video_duration_minutes"] == 9.0  # (120+180+240)/60

    def test_get_stats_completed_jobs_only(self):
        """Test that only completed jobs are counted correctly"""
        token = create_test_user()

        db = next(override_get_db())
        from models.user import User

        user = db.query(User).filter(User.username == "testuser").first()

        # Create jobs with different statuses
        jobs = [
            Job(
                user_id=user.id,
                youtube_url=f"https://youtube.com/watch?v=test{i}",
                status=JobStatus.COMPLETED,
                video_duration=60,
            )
            for i in range(3)
        ]
        jobs.extend(
            [
                Job(
                    user_id=user.id,
                    youtube_url=f"https://youtube.com/watch?v=pending{i}",
                    status=JobStatus.PENDING,
                    video_duration=60,
                )
                for i in range(2)
            ]
        )

        db.add_all(jobs)
        db.commit()
        db.close()

        response = client.get(
            "/api/user/stats", headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["total_jobs"] == 5
        assert data["completed_jobs"] == 3
        assert data["failed_jobs"] == 0

    def test_get_stats_failed_jobs_only(self):
        """Test that only failed jobs are counted correctly"""
        token = create_test_user()

        db = next(override_get_db())
        from models.user import User

        user = db.query(User).filter(User.username == "testuser").first()

        # Create jobs with different statuses
        jobs = [
            Job(
                user_id=user.id,
                youtube_url=f"https://youtube.com/watch?v=failed{i}",
                status=JobStatus.FAILED,
                video_duration=60,
            )
            for i in range(2)
        ]
        jobs.append(
            Job(
                user_id=user.id,
                youtube_url="https://youtube.com/watch?v=processing",
                status=JobStatus.PROCESSING,
                video_duration=60,
            )
        )

        db.add_all(jobs)
        db.commit()
        db.close()

        response = client.get(
            "/api/user/stats", headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["total_jobs"] == 3
        assert data["completed_jobs"] == 0
        assert data["failed_jobs"] == 2

    def test_get_stats_video_duration_calculation(self):
        """Test total video duration calculation"""
        token = create_test_user()

        db = next(override_get_db())
        from models.user import User

        user = db.query(User).filter(User.username == "testuser").first()

        # Create jobs with various durations
        jobs = [
            Job(
                user_id=user.id,
                youtube_url="https://youtube.com/watch?v=test1",
                status=JobStatus.COMPLETED,
                video_duration=300,
            ),  # 5 min
            Job(
                user_id=user.id,
                youtube_url="https://youtube.com/watch?v=test2",
                status=JobStatus.COMPLETED,
                video_duration=600,
            ),  # 10 min
            Job(
                user_id=user.id,
                youtube_url="https://youtube.com/watch?v=test3",
                status=JobStatus.FAILED,
                video_duration=None,
            ),  # No duration
        ]

        db.add_all(jobs)
        db.commit()
        db.close()

        response = client.get(
            "/api/user/stats", headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 200
        data = response.json()
        # Only jobs with non-null duration are counted
        assert data["total_video_duration_minutes"] == 15.0  # (300+600)/60

    def test_get_stats_account_age(self):
        """Test account age calculation"""
        token = create_test_user()

        response = client.get(
            "/api/user/stats", headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 200
        data = response.json()
        # Account created just now, should be 0 days old
        assert data["account_age_days"] == 0
        assert "created_at" in data

    def test_get_stats_no_token(self):
        """Test statistics retrieval without authentication token"""
        response = client.get("/api/user/stats")

        assert response.status_code == 401

    def test_get_stats_invalid_token(self):
        """Test statistics retrieval with invalid token"""
        response = client.get(
            "/api/user/stats", headers={"Authorization": "Bearer invalid_token"}
        )

        assert response.status_code == 401


class TestGetUserHistory:
    """Tests for GET /user/history endpoint"""

    def test_get_history_success(self):
        """Test successful history retrieval with pagination"""
        token = create_test_user()

        # Create some jobs for user
        db = TestingSessionLocal()
        try:
            from models.user import User

            user = db.query(User).filter(User.username == "testuser").first()

            # Create 15 jobs
            jobs = []
            for i in range(15):
                job = Job(
                    user_id=user.id,
                    youtube_url=f"https://youtube.com/watch?v=hist{i}",
                    status=JobStatus.COMPLETED,
                    video_title=f"Test Video {i}",
                    video_duration=60,
                )
                jobs.append(job)

            db.add_all(jobs)
            db.commit()
        finally:
            db.close()

        # Get first page
        response = client.get(
            "/api/user/history?page=1&size=10",
            headers={"Authorization": f"Bearer {token}"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 15
        assert data["page"] == 1
        assert data["size"] == 10
        assert data["pages"] == 2
        assert len(data["items"]) == 10

        # Verify ordering (newest first usually, but checking existence)
        assert data["items"][0]["youtube_url"] is not None

        # Get second page
        response = client.get(
            "/api/user/history?page=2&size=10",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 5

    def test_get_history_empty(self):
        """Test history for user with no jobs"""
        token = create_test_user()

        response = client.get(
            "/api/user/history", headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert len(data["items"]) == 0

    def test_get_history_invalid_pagination(self):
        """Test with invalid page parameters"""
        token = create_test_user()

        response = client.get(
            "/api/user/history?page=0&size=10",
            headers={"Authorization": f"Bearer {token}"},
        )
        # Should default to page 1 or error? Usually FastAPI handles >=1 validation
        # Assuming defaults or validation. If validation fails, 422.
        # If flexible, 200.
        # Let's check status code for 422 if we applied strict validation,
        # but standard is often ignoring or erroring.
        # Given I didn't see strict validation implementation, I'll expect standard behavior.
        # It triggers 422 validation error
        assert response.status_code == 422

    def test_get_history_no_token(self):
        """Test without auth token"""
        response = client.get("/api/user/history")
        assert response.status_code == 401
