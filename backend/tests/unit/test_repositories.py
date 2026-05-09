import pytest
from unittest.mock import MagicMock
import uuid
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from models import Job, JobStatus, Tutorial, TutorialStep
from repositories.job_repository import JobRepository
from repositories.tutorial_repository import TutorialRepository


class TestJobRepository:
    """Test cases for JobRepository"""

    @pytest.fixture
    def mock_db(self):
        return MagicMock(spec=Session)

    def test_create_job(self, mock_db):
        """Test creating a new job"""
        url = "http://youtube.com/test"
        user_id = uuid.uuid4()

        job = JobRepository.create_job(mock_db, url, user_id)

        assert job.youtube_url == url
        assert job.user_id == user_id
        assert job.status == JobStatus.PENDING
        mock_db.add.assert_called_once_with(job)
        mock_db.commit.assert_called_once()
        mock_db.refresh.assert_called_once_with(job)

    def test_create_job_error(self, mock_db):
        """Test error handling during job creation"""
        mock_db.commit.side_effect = SQLAlchemyError("DB Error")

        with pytest.raises(SQLAlchemyError):
            JobRepository.create_job(mock_db, "http://url")

        mock_db.rollback.assert_called_once()

    def test_get_job(self, mock_db):
        """Test retrieving a job"""
        job_id = uuid.uuid4()
        mock_job = MagicMock(spec=Job)
        mock_db.query.return_value.filter.return_value.first.return_value = mock_job

        result = JobRepository.get_job(mock_db, job_id)

        assert result == mock_job
        mock_db.query.assert_called_with(Job)

    def test_update_status(self, mock_db):
        """Test updating job status"""
        job_id = uuid.uuid4()
        mock_job = MagicMock(spec=Job)
        # Mock get_job internal call
        with pytest.raises(TypeError):
            # We can't easily mock the static method create_job calls unless we patch the class
            # But for update_status, it calls JobRepository.get_job.
            # We can mock the db query inside get_job instead.
            pass

        # Setup mock return for the query inside get_job
        mock_db.query.return_value.filter.return_value.first.return_value = mock_job

        result = JobRepository.update_status(
            mock_db, job_id, JobStatus.PROCESSING, 50, "Processing"
        )

        assert result == mock_job
        assert mock_job.status == JobStatus.PROCESSING
        assert mock_job.progress == 50
        assert mock_job.message == "Processing"
        mock_db.commit.assert_called_once()

    def test_update_status_not_found(self, mock_db):
        """Test updating non-existent job"""
        mock_db.query.return_value.filter.return_value.first.return_value = None

        result = JobRepository.update_status(
            mock_db, uuid.uuid4(), JobStatus.PROCESSING, 50
        )

        assert result is None
        mock_db.commit.assert_not_called()

    def test_complete_job(self, mock_db):
        """Test completing a job"""
        mock_job = MagicMock(spec=Job)
        mock_db.query.return_value.filter.return_value.first.return_value = mock_job

        result = JobRepository.complete_job(
            mock_db, uuid.uuid4(), video_title="Done", video_duration=120
        )

        assert result == mock_job
        assert mock_job.status == JobStatus.COMPLETED
        assert mock_job.progress == 100
        assert mock_job.video_title == "Done"
        assert mock_job.video_duration == 120
        mock_db.commit.assert_called_once()

    def test_fail_job(self, mock_db):
        """Test failing a job"""
        mock_job = MagicMock(spec=Job)
        mock_db.query.return_value.filter.return_value.first.return_value = mock_job

        result = JobRepository.fail_job(mock_db, uuid.uuid4(), "Error")

        assert result == mock_job
        assert mock_job.status == JobStatus.FAILED
        assert mock_job.error_message == "Error"
        mock_db.commit.assert_called_once()

    def test_get_all_jobs_filters(self, mock_db):
        """Test listing jobs with filters"""
        user_id = uuid.uuid4()
        status = JobStatus.COMPLETED

        # Setup query chain
        query_mock = mock_db.query.return_value

        JobRepository.get_all_jobs(mock_db, user_id=user_id, status=status)

        # Verify chained calls exist (simplified verification)
        assert mock_db.query.called
        assert query_mock.filter.called

    def test_delete_old_jobs(self, mock_db):
        """Test cleanup of old jobs"""
        mock_db.query.return_value.filter.return_value.delete.return_value = 5

        count = JobRepository.delete_old_jobs(mock_db, days_old=30)

        assert count == 5
        mock_db.commit.assert_called_once()


class TestTutorialRepository:
    """Test cases for TutorialRepository"""

    @pytest.fixture
    def mock_db(self):
        return MagicMock(spec=Session)

    def test_create_tutorial(self, mock_db):
        """Test creating a tutorial"""
        job_id = uuid.uuid4()

        tut = TutorialRepository.create_tutorial(
            mock_db, job_id, "Title", "Trans", "path/to/html"
        )

        assert tut.job_id == job_id
        assert tut.title == "Title"
        mock_db.add.assert_called_once()
        mock_db.commit.assert_called_once()

    def test_get_tutorial_by_job(self, mock_db):
        """Test retrieving tutorial by job ID"""
        mock_tut = MagicMock(spec=Tutorial)
        mock_db.query.return_value.options.return_value.filter.return_value.first.return_value = mock_tut

        result = TutorialRepository.get_tutorial_by_job(mock_db, uuid.uuid4())

        assert result == mock_tut

    def test_update_tutorial(self, mock_db):
        """Test updating tutorial fields"""
        mock_tut = MagicMock(spec=Tutorial)
        # Mock get_tutorial query structure
        # query(Tutorial).options(...).filter(...).first()
        mock_db.query.return_value.options.return_value.filter.return_value.first.return_value = mock_tut

        result = TutorialRepository.update_tutorial(
            mock_db, uuid.uuid4(), title="New Title", summary="New Summary"
        )

        assert result == mock_tut
        assert mock_tut.title == "New Title"
        assert mock_tut.summary == "New Summary"
        mock_db.commit.assert_called_once()

    def test_delete_tutorial(self, mock_db):
        """Test deleting a tutorial"""
        mock_tut = MagicMock(spec=Tutorial)
        mock_db.query.return_value.filter.return_value.first.return_value = mock_tut

        result = TutorialRepository.delete_tutorial(mock_db, uuid.uuid4())

        assert result is True
        mock_db.delete.assert_called_once_with(mock_tut)
        mock_db.commit.assert_called_once()

    def test_add_tutorial_step(self, mock_db):
        """Test adding a single step"""
        tut_id = uuid.uuid4()

        # Mock step count query
        mock_db.query.return_value.filter.return_value.first.return_value = (
            MagicMock()
        )  # Tutorial exists
        mock_db.query.return_value.filter.return_value.count.return_value = 5

        step = TutorialRepository.add_tutorial_step(mock_db, tut_id, 1, 10.5, "Step 1")

        assert step.step_number == 1
        assert step.timestamp == "00:00:10"
        mock_db.add.assert_called_once()
        mock_db.commit.call_count >= 1  # One for adding step, one for updating count

    def test_create_tutorial_steps(self, mock_db):
        """Test batch creation of steps"""
        tut_id = uuid.uuid4()
        steps_data = [
            {"step_number": 1, "timestamp": 0, "title": "S1", "description": "D1"},
            {"step_number": 2, "timestamp": 10, "title": "S2", "description": "D2"},
        ]

        # Mock tutorial retrieval for count update
        mock_db.query.return_value.filter.return_value.first.return_value = MagicMock()

        steps = TutorialRepository.create_tutorial_steps(mock_db, tut_id, steps_data)

        assert len(steps) == 2
        mock_db.add_all.assert_called_once()
        mock_db.commit.assert_called()

    def test_update_tutorial_step(self, mock_db):
        """Test updating a specific step"""
        mock_step = MagicMock(spec=TutorialStep)
        mock_db.query.return_value.filter.return_value.first.return_value = mock_step

        result = TutorialRepository.update_tutorial_step(
            mock_db, uuid.uuid4(), title="Updated Step"
        )

        assert result == mock_step
        assert mock_step.title == "Updated Step"
        mock_db.commit.assert_called_once()

    def test_search_tutorials(self, mock_db):
        """Test searching tutorials"""
        mock_tuts = [MagicMock(spec=Tutorial), MagicMock(spec=Tutorial)]
        mock_db.query.return_value.filter.return_value.limit.return_value.all.return_value = mock_tuts

        results = TutorialRepository.search_tutorials(mock_db, "test")

        assert len(results) == 2
        assert mock_db.query.called
