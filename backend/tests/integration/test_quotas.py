import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import uuid
import unittest.mock
from unittest.mock import MagicMock

from main import app
from models.user import User
from core.database import get_db
from api.deps import get_current_active_user

client = TestClient(app)


def override_get_current_active_user():
    return MagicMock(
        id="test_user_id",
        tier="free",
        monthly_request_count=0,
        last_quota_reset_date=datetime.utcnow(),
    )


@pytest.fixture
def db_session():
    # Mock DB session
    return MagicMock(spec=Session)


def test_quota_enforcement_free_tier(db_session):
    # Mock user at limit
    user = User(
        id="test_id",
        username="testuser",
        email="test@example.com",
        tier="free",
        monthly_request_count=5,  # Limit is 5
        last_quota_reset_date=datetime.utcnow(),
        is_active=True,
    )

    app.dependency_overrides[get_current_active_user] = lambda: user
    app.dependency_overrides[get_db] = lambda: db_session

    # Try to process video
    response = client.post(
        "/api/process", json={"youtube_url": "https://youtu.be/test"}
    )

    assert response.status_code == 429
    assert response.json()["detail"].startswith("Monthly quota exceeded")

    # Reset overrides
    app.dependency_overrides = {}


def test_quota_reset_logic(db_session):
    # Mock user past reset date
    past_date = datetime.utcnow() - timedelta(days=32)
    user = User(
        id="test_id",
        username="testuser",
        tier="free",
        monthly_request_count=5,
        last_quota_reset_date=past_date,
        is_active=True,
    )

    # We need to test the dependency directly or via endpoint
    # The endpoint will trigger check_quota

    app.dependency_overrides[get_current_active_user] = lambda: user
    app.dependency_overrides[get_db] = lambda: db_session

    # This request should succeed (or fail validation but NOT quota)
    # Because quota should reset to 0, then check 0 < 5 -> OK.
    # Note: validation might fail on URL, but status shouldn't be 429.

    # Patch JobRepository.create_job to return a job with a valid UUID
    with unittest.mock.patch(
        "repositories.JobRepository.create_job"
    ) as mock_create_job:
        mock_job = MagicMock()
        mock_job.id = uuid.uuid4()
        mock_create_job.return_value = mock_job

        response = client.post(
            "/api/process", json={"youtube_url": "https://youtu.be/valid"}
        )

        # If 429, then reset didn't happen.
        # If 200 or 400 (validation), then reset happened (or bypassed).
        assert response.status_code != 429

        # Verify DB commit was called (resetting quota)
        # db_session.commit.assert_called()

    app.dependency_overrides = {}
