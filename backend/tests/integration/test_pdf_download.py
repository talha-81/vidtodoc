import sys
import os
from pathlib import Path  # noqa: F401
from unittest.mock import MagicMock, patch, mock_open
import pytest
import asyncio  # noqa: F401
from fastapi import Response  # noqa: F401

# Add backend to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from api.download import download_pdf
from utils.status_manager import processing_status
from core.exceptions import (
    JobNotFoundException,
    InvalidJobStatusException,
    FileNotFoundException,
)
from models.job import JobStatus


@pytest.fixture
def mock_pdf_generator():
    """Mock PDFGenerator class"""
    with patch("api.download.PDFGenerator") as mock:
        yield mock


@pytest.fixture
def mock_exists():
    """Mock Path.exists()"""
    with patch("pathlib.Path.exists") as mock:
        yield mock


@pytest.fixture
def mock_stat():
    """Mock Path.stat()"""
    with patch("pathlib.Path.stat") as mock:
        yield mock


@pytest.fixture
def mock_open_file():
    """Mock built-in open()"""
    with patch("builtins.open", mock_open(read_data=b"fake pdf data")) as mock:
        yield mock


@pytest.mark.asyncio
async def test_download_pdf(mock_stat, mock_exists, mock_open_file, mock_pdf_generator):
    """Test PDF download endpoint"""
    # Setup mock data
    job_id = "test_job_id"
    processing_status[job_id] = {
        "status": "completed",
        "tutorial_data": {"title": "Test Tutorial"},
        "job_dir": "/tmp/test_job",
    }

    # Mock PDF generation
    mock_pdf_path = MagicMock()
    mock_pdf_generator.generate.return_value = mock_pdf_path
    mock_pdf_path.exists.return_value = True
    mock_pdf_path.stat.return_value.st_size = 1024  # 1KB

    # Mock file existence and size for the route check
    mock_exists.return_value = True
    mock_stat.return_value.st_size = 1024

    # Mock dependencies
    mock_db = MagicMock()
    mock_user = MagicMock()

    # Mock Repository calls
    with (
        patch("api.download.JobRepository") as mock_job_repo,
        patch("api.download.TutorialRepository") as mock_tut_repo,
        patch("api.download.validate_job_id") as mock_validate,
    ):
        # Setup repository returns
        mock_job = MagicMock()
        mock_job.status = "completed"
        mock_job.youtube_url = "http://youtube.com/watch?v=123"
        mock_job_repo.get_job.return_value = mock_job

        mock_tutorial = MagicMock()
        mock_tutorial.title = "Test Tutorial"
        mock_tutorial.steps = []
        mock_tut_repo.get_tutorial_by_job.return_value = mock_tutorial

        mock_validate.return_value = job_id

        # Call the async function with dependencies
        response = await download_pdf(job_id, db=mock_db, current_user=mock_user)

    # Verify response - FileResponse attributes
    assert response.media_type == "application/pdf"
    # FileResponse sets filename parameter which creates Content-Disposition header
    assert response.filename == "Test_Tutorial.pdf"
    # Check custom headers we set
    assert response.headers["cache-control"] == "no-cache"
    assert response.headers["access-control-expose-headers"] == "Content-Disposition"

    # Cleanup
    if job_id in processing_status:
        del processing_status[job_id]


@pytest.mark.asyncio
async def test_download_pdf_job_not_found():
    """Test PDF download with non-existent job"""
    # Use a valid UUID format that definitely doesn't exist
    non_existent_id = "00000000-0000-0000-0000-000000000000"
    # Mock dependencies
    mock_db = MagicMock()
    mock_user = MagicMock()

    # Need to mock validate_job_id to return the ID, and JobRepository to return None
    with (
        patch("api.download.JobRepository") as mock_job_repo,
        patch("api.download.validate_job_id") as mock_validate,
    ):
        mock_validate.return_value = non_existent_id
        mock_job_repo.get_job.return_value = None

        with pytest.raises(JobNotFoundException) as exc_info:
            await download_pdf(non_existent_id, db=mock_db, current_user=mock_user)

    assert exc_info.value.details["job_id"] == non_existent_id


@pytest.mark.asyncio
async def test_download_pdf_not_completed(mock_pdf_generator):
    """Test PDF download before job is completed"""
    job_id = "incomplete_job"

    # Mock dependencies
    mock_db = MagicMock()
    mock_user = MagicMock()

    with (
        patch("api.download.JobRepository") as mock_job_repo,
        patch("api.download.validate_job_id") as mock_validate,
    ):
        # Setup incomplete job
        mock_job = MagicMock()
        mock_job.status = JobStatus.PROCESSING
        mock_job_repo.get_job.return_value = mock_job
        mock_validate.return_value = job_id

        with pytest.raises(InvalidJobStatusException) as exc_info:
            await download_pdf(job_id, db=mock_db, current_user=mock_user)

    assert exc_info.value.details["current_status"] == "processing"
    assert exc_info.value.details["expected_status"] == "completed"

    # Cleanup
    if job_id in processing_status:
        del processing_status[job_id]


@pytest.mark.asyncio
async def test_download_pdf_file_not_found(mock_pdf_generator):
    """Test PDF download when file doesn't exist"""
    job_id = "test_job_no_file"

    # Mock dependencies
    mock_db = MagicMock()
    mock_user = MagicMock()

    with (
        patch("api.download.JobRepository") as mock_job_repo,
        patch("api.download.TutorialRepository") as mock_tut_repo,
        patch("api.download.validate_job_id") as mock_validate,
    ):
        # Setup completed job
        mock_job = MagicMock()
        mock_job.status = "completed"
        mock_job_repo.get_job.return_value = mock_job

        mock_tutorial = MagicMock()
        mock_tutorial.title = "Test Tutorial"
        mock_tutorial.steps = []
        mock_tut_repo.get_tutorial_by_job.return_value = mock_tutorial

        mock_validate.return_value = job_id

        # Mock PDF generation to return a path that doesn't exist
        mock_pdf_path = MagicMock()
        mock_pdf_path.exists.return_value = False
        mock_pdf_generator.generate.return_value = mock_pdf_path

        with pytest.raises(FileNotFoundException) as exc_info:
            await download_pdf(job_id, db=mock_db, current_user=mock_user)

    assert "File not found" in exc_info.value.message

    # Cleanup
    if job_id in processing_status:
        del processing_status[job_id]
