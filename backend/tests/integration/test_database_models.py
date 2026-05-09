"""
Tests for database models
"""

import pytest
from datetime import datetime  # noqa: F401
import uuid

from models import Job, JobStatus, Tutorial, TutorialStep, User, UsageMetric


class TestJobModel:
    """Test suite for Job model"""

    def test_create_job(self, test_db):
        """Test creating a job"""
        job = Job(
            youtube_url="https://www.youtube.com/watch?v=test123",
            status=JobStatus.PENDING,
            progress=0,
        )
        test_db.add(job)
        test_db.commit()
        test_db.refresh(job)

        assert job.id is not None
        assert isinstance(job.id, uuid.UUID)
        assert job.youtube_url == "https://www.youtube.com/watch?v=test123"
        assert job.status == JobStatus.PENDING
        assert job.progress == 0
        assert job.created_at is not None
        assert job.updated_at is not None

    def test_job_status_enum(self, test_db):
        """Test job status transitions"""
        job = Job(
            youtube_url="https://www.youtube.com/watch?v=test", status=JobStatus.PENDING
        )
        test_db.add(job)
        test_db.commit()

        # Test status transitions
        job.status = JobStatus.PROCESSING
        test_db.commit()
        assert job.status == JobStatus.PROCESSING

        job.status = JobStatus.COMPLETED
        test_db.commit()
        assert job.status == JobStatus.COMPLETED

    def test_job_progress_update(self, test_db):
        """Test updating job progress"""
        job = Job(
            youtube_url="https://www.youtube.com/watch?v=test",
            status=JobStatus.PROCESSING,
            progress=0,
        )
        test_db.add(job)
        test_db.commit()

        job.progress = 50
        test_db.commit()
        test_db.refresh(job)

        assert job.progress == 50

    def test_job_with_video_title(self, test_db):
        """Test job with video title"""
        job = Job(
            youtube_url="https://www.youtube.com/watch?v=test",
            video_title="Test Video Title",
            status=JobStatus.PENDING,
        )
        test_db.add(job)
        test_db.commit()
        test_db.refresh(job)

        assert job.video_title == "Test Video Title"

    def test_job_failure(self, test_db):
        """Test job failure with error message"""
        job = Job(
            youtube_url="https://www.youtube.com/watch?v=test",
            status=JobStatus.FAILED,
            message="Download failed: Network error",
        )
        test_db.add(job)
        test_db.commit()
        test_db.refresh(job)

        assert job.status == JobStatus.FAILED
        assert "Network error" in job.message


class TestTutorialModel:
    """Test suite for Tutorial model"""

    def test_create_tutorial(self, test_db):
        """Test creating a tutorial"""
        # First create a job
        job = Job(
            youtube_url="https://www.youtube.com/watch?v=test",
            status=JobStatus.COMPLETED,
        )
        test_db.add(job)
        test_db.commit()

        # Create tutorial
        tutorial = Tutorial(
            job_id=job.id,
            title="Test Tutorial",
            description="Test description",
            summary="Test summary",
            transcript="Test transcript",
            total_steps=2,
            html_path="/tmp/test/tutorial.html",
        )
        test_db.add(tutorial)
        test_db.commit()
        test_db.refresh(tutorial)

        assert tutorial.id is not None
        assert tutorial.job_id == job.id
        assert tutorial.title == "Test Tutorial"
        assert tutorial.total_steps == 2
        assert tutorial.created_at is not None

    def test_tutorial_job_relationship(self, test_db):
        """Test relationship between tutorial and job"""
        job = Job(
            youtube_url="https://www.youtube.com/watch?v=test",
            status=JobStatus.COMPLETED,
        )
        test_db.add(job)
        test_db.commit()

        tutorial = Tutorial(
            job_id=job.id,
            title="Test Tutorial",
            total_steps=1,
            html_path="/tmp/test.html",
            transcript="Test transcript",
        )
        test_db.add(tutorial)
        test_db.commit()
        test_db.refresh(tutorial)

        # Test relationship
        assert tutorial.job is not None
        assert tutorial.job.id == job.id

    def test_tutorial_with_steps(self, test_db):
        """Test tutorial with steps relationship"""
        job = Job(
            youtube_url="https://www.youtube.com/watch?v=test",
            status=JobStatus.COMPLETED,
        )
        test_db.add(job)
        test_db.commit()

        tutorial = Tutorial(
            job_id=job.id,
            title="Test Tutorial",
            total_steps=2,
            html_path="/tmp/test.html",
            transcript="Test transcript",
        )
        test_db.add(tutorial)
        test_db.commit()

        # Add steps
        step1 = TutorialStep(
            tutorial_id=tutorial.id,
            step_number=1,
            timestamp="00:00:00",
            timestamp_seconds=0,
            title="Step 1",
            description="First step",
        )
        step2 = TutorialStep(
            tutorial_id=tutorial.id,
            step_number=2,
            timestamp="00:00:10",
            timestamp_seconds=10,
            title="Step 2",
            description="Second step",
        )
        test_db.add_all([step1, step2])
        test_db.commit()
        test_db.refresh(tutorial)

        assert len(tutorial.steps) == 2
        assert tutorial.steps[0].step_number == 1
        assert tutorial.steps[1].step_number == 2


class TestTutorialStepModel:
    """Test suite for TutorialStep model"""

    def test_create_tutorial_step(self, test_db):
        """Test creating a tutorial step"""
        # Create job and tutorial first
        job = Job(
            youtube_url="https://www.youtube.com/watch?v=test",
            status=JobStatus.COMPLETED,
        )
        test_db.add(job)
        test_db.commit()

        tutorial = Tutorial(
            job_id=job.id,
            title="Test",
            total_steps=1,
            html_path="/tmp/test.html",
            transcript="Test transcript",
        )
        test_db.add(tutorial)
        test_db.commit()

        # Create step
        step = TutorialStep(
            tutorial_id=tutorial.id,
            step_number=1,
            timestamp="00:00:05",
            timestamp_seconds=5,
            title="Test Step",
            description="Test description",
            image_path="/tmp/frames/frame_1.jpg",
        )
        test_db.add(step)
        test_db.commit()
        test_db.refresh(step)

        assert step.id is not None
        assert step.tutorial_id == tutorial.id
        assert step.step_number == 1
        assert step.timestamp == "00:00:05"
        assert step.timestamp_seconds == 5
        assert step.title == "Test Step"
        assert step.image_path == "/tmp/frames/frame_1.jpg"

    def test_step_ordering(self, test_db):
        """Test that steps maintain order"""
        job = Job(
            youtube_url="https://www.youtube.com/watch?v=test",
            status=JobStatus.COMPLETED,
        )
        test_db.add(job)
        test_db.commit()

        tutorial = Tutorial(
            job_id=job.id,
            title="Test",
            total_steps=3,
            html_path="/tmp/test.html",
            transcript="Test transcript",
        )
        test_db.add(tutorial)
        test_db.commit()

        # Add steps in random order
        step3 = TutorialStep(
            tutorial_id=tutorial.id,
            step_number=3,
            timestamp="00:00:20",
            timestamp_seconds=20,
            title="Step 3",
            description="Step 3 desc",
        )
        step1 = TutorialStep(
            tutorial_id=tutorial.id,
            step_number=1,
            timestamp="00:00:00",
            timestamp_seconds=0,
            title="Step 1",
            description="Step 1 desc",
        )
        step2 = TutorialStep(
            tutorial_id=tutorial.id,
            step_number=2,
            timestamp="00:00:10",
            timestamp_seconds=10,
            title="Step 2",
            description="Step 2 desc",
        )
        test_db.add_all([step3, step1, step2])
        test_db.commit()
        test_db.refresh(tutorial)

        # Steps should be ordered by step_number
        steps = sorted(tutorial.steps, key=lambda s: s.step_number)
        assert steps[0].step_number == 1
        assert steps[1].step_number == 2
        assert steps[2].step_number == 3


class TestUserModel:
    """Test suite for User model"""

    def test_create_user(self, test_db):
        """Test creating a user"""
        user = User(
            email="test@example.com",
            username="testuser",
            hashed_password="hashed_secret",
        )
        test_db.add(user)
        test_db.commit()
        test_db.refresh(user)

        assert user.id is not None
        assert user.email == "test@example.com"
        assert user.username == "testuser"
        assert user.created_at is not None

    def test_user_unique_email(self, test_db):
        """Test that email must be unique"""
        user1 = User(
            email="test@example.com", username="user1", hashed_password="hashed_secret"
        )
        test_db.add(user1)
        test_db.commit()

        user2 = User(
            email="test@example.com", username="user2", hashed_password="hashed_secret"
        )
        test_db.add(user2)

        with pytest.raises(Exception):  # Should raise integrity error
            test_db.commit()

        test_db.rollback()


class TestUsageMetricModel:
    """Test suite for UsageMetric model"""

    def test_create_usage_metric(self, test_db):
        """Test creating a usage metric"""
        job = Job(
            youtube_url="https://www.youtube.com/watch?v=test",
            status=JobStatus.COMPLETED,
        )
        test_db.add(job)
        test_db.commit()

        metric = UsageMetric(
            job_id=job.id,
            action="video_processed",
            extra_data={"tokens_used": 1500, "api_calls": 3, "processing_time": 45.5},
        )
        test_db.add(metric)
        test_db.commit()
        test_db.refresh(metric)

        assert metric.id is not None
        assert metric.job_id == job.id
        assert metric.extra_data["tokens_used"] == 1500
        assert metric.extra_data["api_calls"] == 3
        assert metric.extra_data["processing_time"] == 45.5
        assert metric.created_at is not None
