"""
Tests for database repositories
"""

import pytest  # noqa: F401
from datetime import datetime, timedelta
import uuid

from models import Job, JobStatus, Tutorial, TutorialStep  # noqa: F401
from repositories import JobRepository, TutorialRepository


class TestJobRepository:
    """Test suite for JobRepository"""

    def test_create_job(self, test_db):
        """Test creating a job via repository"""
        job = JobRepository.create_job(
            test_db, youtube_url="https://www.youtube.com/watch?v=test123"
        )

        assert job.id is not None
        assert isinstance(job.id, uuid.UUID)
        assert job.youtube_url == "https://www.youtube.com/watch?v=test123"
        assert job.status == JobStatus.PENDING
        assert job.progress == 0

    def test_get_job(self, test_db):
        """Test retrieving a job by ID"""
        # Create job
        job = JobRepository.create_job(
            test_db, youtube_url="https://www.youtube.com/watch?v=test"
        )
        job_id = job.id

        # Retrieve job
        retrieved_job = JobRepository.get_job(test_db, job_id)

        assert retrieved_job is not None
        assert retrieved_job.id == job_id
        assert retrieved_job.youtube_url == job.youtube_url

    def test_get_nonexistent_job(self, test_db):
        """Test retrieving a job that doesn't exist"""
        fake_id = uuid.uuid4()
        job = JobRepository.get_job(test_db, fake_id)

        assert job is None

    def test_update_job_status(self, test_db):
        """Test updating job status"""
        job = JobRepository.create_job(
            test_db, youtube_url="https://www.youtube.com/watch?v=test"
        )

        # Update to processing
        JobRepository.update_status(
            test_db,
            job.id,
            JobStatus.PROCESSING,
            progress=25,
            message="Processing video",
        )

        updated_job = JobRepository.get_job(test_db, job.id)
        assert updated_job.status == JobStatus.PROCESSING
        assert updated_job.progress == 25
        assert updated_job.message == "Processing video"

    def test_complete_job(self, test_db):
        """Test completing a job"""
        job = JobRepository.create_job(
            test_db, youtube_url="https://www.youtube.com/watch?v=test"
        )

        JobRepository.complete_job(test_db, job.id, video_title="Test Video")

        completed_job = JobRepository.get_job(test_db, job.id)
        assert completed_job.status == JobStatus.COMPLETED
        assert completed_job.progress == 100
        assert completed_job.video_title == "Test Video"
        assert completed_job.completed_at is not None

    def test_fail_job(self, test_db):
        """Test marking a job as failed"""
        job = JobRepository.create_job(
            test_db, youtube_url="https://www.youtube.com/watch?v=test"
        )

        error_message = "Download failed: Network error"
        JobRepository.fail_job(test_db, job.id, error_message)

        failed_job = JobRepository.get_job(test_db, job.id)
        assert failed_job.status == JobStatus.FAILED
        assert failed_job.error_message == error_message
        assert failed_job.message == "Processing failed"

    def test_delete_old_jobs(self, test_db):
        """Test deleting old jobs"""
        # Create old job
        old_job = Job(
            youtube_url="https://www.youtube.com/watch?v=old",
            status=JobStatus.COMPLETED,
            created_at=datetime.utcnow() - timedelta(days=35),
        )
        test_db.add(old_job)

        # Create recent job
        recent_job = JobRepository.create_job(
            test_db, youtube_url="https://www.youtube.com/watch?v=recent"
        )
        test_db.commit()

        # Delete jobs older than 30 days
        old_job_id = old_job.id
        deleted_count = JobRepository.delete_old_jobs(test_db, days_old=30)

        assert deleted_count == 1
        # Verify job is gone
        assert test_db.query(Job).filter(Job.id == old_job_id).first() is None
        assert JobRepository.get_job(test_db, recent_job.id) is not None

    def test_get_all_jobs(self, test_db):
        """Test retrieving all jobs"""
        # Create multiple jobs
        JobRepository.create_job(test_db, "https://www.youtube.com/watch?v=1")
        JobRepository.create_job(test_db, "https://www.youtube.com/watch?v=2")
        JobRepository.create_job(test_db, "https://www.youtube.com/watch?v=3")

        jobs = JobRepository.get_all_jobs(test_db)
        assert len(jobs) == 3

    def test_get_jobs_by_status(self, test_db):
        """Test retrieving jobs by status"""
        job1 = JobRepository.create_job(test_db, "https://www.youtube.com/watch?v=1")
        job2 = JobRepository.create_job(test_db, "https://www.youtube.com/watch?v=2")
        JobRepository.create_job(test_db, "https://www.youtube.com/watch?v=3")

        # Update statuses
        JobRepository.update_status(test_db, job1.id, JobStatus.PROCESSING, progress=0)
        JobRepository.complete_job(test_db, job2.id)
        # job3 stays PENDING

        pending_jobs = JobRepository.get_jobs_by_status(test_db, JobStatus.PENDING)
        processing_jobs = JobRepository.get_jobs_by_status(
            test_db, JobStatus.PROCESSING
        )
        completed_jobs = JobRepository.get_jobs_by_status(test_db, JobStatus.COMPLETED)

        assert len(pending_jobs) == 1
        assert len(processing_jobs) == 1
        assert len(completed_jobs) == 1


class TestTutorialRepository:
    """Test suite for TutorialRepository"""

    def test_create_tutorial(self, test_db):
        """Test creating a tutorial via repository"""
        # Create job first
        job = JobRepository.create_job(
            test_db, youtube_url="https://www.youtube.com/watch?v=test"
        )

        tutorial_data = {
            "title": "Test Tutorial",
            "description": "Test description",
            "summary": "Test summary",
            "transcript": "Test transcript",
            "html_path": "/tmp/test/tutorial.html",
        }

        tutorial = TutorialRepository.create_tutorial(test_db, job.id, **tutorial_data)

        assert tutorial.id is not None
        assert tutorial.job_id == job.id
        assert tutorial.title == "Test Tutorial"
        assert tutorial.total_steps == 0

    def test_get_tutorial_by_id(self, test_db):
        """Test retrieving tutorial by ID"""
        job = JobRepository.create_job(test_db, "https://www.youtube.com/watch?v=test")

        tutorial = TutorialRepository.create_tutorial(
            test_db,
            job.id,
            title="Test",
            html_path="/tmp/test.html",
            transcript="Test transcript",
        )

        retrieved = TutorialRepository.get_tutorial(test_db, tutorial.id)
        assert retrieved is not None
        assert retrieved.id == tutorial.id

    def test_get_tutorial_by_job(self, test_db):
        """Test retrieving tutorial by job ID"""
        job = JobRepository.create_job(test_db, "https://www.youtube.com/watch?v=test")

        TutorialRepository.create_tutorial(
            test_db,
            job.id,
            title="Test",
            html_path="/tmp/test.html",
            transcript="Test transcript",
        )

        retrieved = TutorialRepository.get_tutorial_by_job(test_db, job.id)
        assert retrieved is not None
        assert retrieved.job_id == job.id

    def test_add_tutorial_step(self, test_db):
        """Test adding a step to tutorial"""
        job = JobRepository.create_job(test_db, "https://www.youtube.com/watch?v=test")
        tutorial = TutorialRepository.create_tutorial(
            test_db,
            job.id,
            title="Test",
            html_path="/tmp/test.html",
            transcript="Test transcript",
        )

        step = TutorialRepository.add_tutorial_step(
            test_db,
            tutorial.id,
            step_number=1,
            timestamp=5.0,
            title="Step 1",
            description="First step",
            image_path="/tmp/frames/frame_1.jpg",
        )

        assert step.id is not None
        assert step.tutorial_id == tutorial.id
        assert step.step_number == 1

    def test_get_tutorial_steps(self, test_db):
        """Test retrieving all steps for a tutorial"""
        job = JobRepository.create_job(test_db, "https://www.youtube.com/watch?v=test")
        tutorial = TutorialRepository.create_tutorial(
            test_db,
            job.id,
            title="Test",
            html_path="/tmp/test.html",
            transcript="Test transcript",
        )

        # Add multiple steps
        for i in range(1, 4):
            TutorialRepository.add_tutorial_step(
                test_db,
                tutorial.id,
                step_number=i,
                timestamp=i * 10.0,
                title=f"Step {i}",
                description=f"Description {i}",
            )

        steps = TutorialRepository.get_tutorial_steps(test_db, tutorial.id)
        assert len(steps) == 3
        assert steps[0].step_number == 1
        assert steps[2].step_number == 3

    def test_update_tutorial(self, test_db):
        """Test updating tutorial data"""
        job = JobRepository.create_job(test_db, "https://www.youtube.com/watch?v=test")
        tutorial = TutorialRepository.create_tutorial(
            test_db,
            job.id,
            title="Original Title",
            html_path="/tmp/test.html",
            transcript="Test transcript",
        )

        TutorialRepository.update_tutorial(
            test_db,
            tutorial.id,
            title="Updated Title",
            description="Updated description",
        )

        updated = TutorialRepository.get_tutorial(test_db, tutorial.id)
        assert updated.title == "Updated Title"
        assert updated.description == "Updated description"

    def test_delete_tutorial(self, test_db):
        """Test deleting a tutorial"""
        job = JobRepository.create_job(test_db, "https://www.youtube.com/watch?v=test")
        tutorial = TutorialRepository.create_tutorial(
            test_db,
            job.id,
            title="Test",
            html_path="/tmp/test.html",
            transcript="Test transcript",
        )
        tutorial_id = tutorial.id

        # Add a step
        TutorialRepository.add_tutorial_step(
            test_db, tutorial.id, step_number=1, timestamp=0.0, title="Step 1"
        )

        # Delete tutorial
        deleted = TutorialRepository.delete_tutorial(test_db, tutorial_id)
        assert deleted is True

        # Verify deletion
        assert TutorialRepository.get_tutorial(test_db, tutorial_id) is None

    def test_get_all_tutorials(self, test_db):
        """Test retrieving all tutorials"""
        job1 = JobRepository.create_job(test_db, "https://www.youtube.com/watch?v=1")
        job2 = JobRepository.create_job(test_db, "https://www.youtube.com/watch?v=2")

        TutorialRepository.create_tutorial(
            test_db,
            job1.id,
            title="Tutorial 1",
            html_path="/tmp/1.html",
            transcript="Test transcript",
        )
        TutorialRepository.create_tutorial(
            test_db,
            job2.id,
            title="Tutorial 2",
            html_path="/tmp/2.html",
            transcript="Test transcript",
        )

        tutorials = TutorialRepository.get_all_tutorials(test_db)
        assert len(tutorials) == 2


class TestRepositoryIntegration:
    """Integration tests for repositories working together"""

    def test_job_to_tutorial_workflow(self, test_db):
        """Test complete workflow from job creation to tutorial with steps"""
        # Create job
        job = JobRepository.create_job(
            test_db, youtube_url="https://www.youtube.com/watch?v=test"
        )

        # Update job to processing
        JobRepository.update_status(test_db, job.id, JobStatus.PROCESSING, progress=50)

        # Create tutorial
        tutorial = TutorialRepository.create_tutorial(
            test_db,
            job.id,
            title="Complete Tutorial",
            description="Full workflow test",
            html_path="/tmp/complete.html",
            transcript="Test transcript",
        )

        # Add steps
        TutorialRepository.add_tutorial_step(
            test_db,
            tutorial.id,
            step_number=1,
            timestamp=0.0,
            title="Introduction",
            description="Getting started",
        )
        TutorialRepository.add_tutorial_step(
            test_db,
            tutorial.id,
            step_number=2,
            timestamp=10.0,
            title="Main Content",
            description="Core concepts",
        )

        # Complete job
        JobRepository.complete_job(test_db, job.id, video_title="Test Video")

        # Verify everything
        final_job = JobRepository.get_job(test_db, job.id)
        final_tutorial = TutorialRepository.get_tutorial_by_job(test_db, job.id)
        final_steps = TutorialRepository.get_tutorial_steps(test_db, tutorial.id)

        assert final_job.status == JobStatus.COMPLETED
        assert final_tutorial.title == "Complete Tutorial"
        assert len(final_steps) == 2
        assert final_steps[0].title == "Introduction"
        assert final_steps[1].title == "Main Content"

    def test_cascade_delete(self, test_db):
        """Test that deleting a tutorial cascades to steps"""
        job = JobRepository.create_job(test_db, "https://www.youtube.com/watch?v=test")
        tutorial = TutorialRepository.create_tutorial(
            test_db,
            job.id,
            title="Test",
            html_path="/tmp/test.html",
            transcript="Test transcript",
        )

        # Add steps
        TutorialRepository.add_tutorial_step(
            test_db, tutorial.id, step_number=1, timestamp=0.0, title="Step 1"
        )
        TutorialRepository.add_tutorial_step(
            test_db, tutorial.id, step_number=2, timestamp=10.0, title="Step 2"
        )

        tutorial_id = tutorial.id

        # Delete tutorial
        TutorialRepository.delete_tutorial(test_db, tutorial_id)

        # Verify steps are also deleted
        steps = TutorialRepository.get_tutorial_steps(test_db, tutorial_id)
        assert len(steps) == 0
