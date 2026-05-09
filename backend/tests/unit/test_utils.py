import pytest
from utils.status_manager import StatusManager, processing_status


@pytest.fixture(autouse=True)
def clean_processing_status():
    # Setup: Clear dictionary
    processing_status.clear()
    yield
    # Teardown: Clear dictionary
    processing_status.clear()


def test_update_status():
    job_id = "test-job-1"
    manager = StatusManager(job_id)

    manager.update("processing", 10, "Started")

    status = manager.get_status()
    assert status["status"] == "processing"
    assert status["progress"] == 10
    assert status["message"] == "Started"


def test_update_progress():
    job_id = "test-job-2"
    manager = StatusManager(job_id)

    manager.update("downloading", 20)
    manager.update("downloading", 50)

    status = manager.get_status()
    assert status["progress"] == 50
    assert status["status"] == "downloading"


def test_complete_job():
    job_id = "test-job-3"
    manager = StatusManager(job_id)

    tutorial_data = {"step": 1}
    manager.complete("/path/to/html", tutorial_data, "/path/to/job")

    status = manager.get_status()
    assert status["status"] == "completed"
    assert status["progress"] == 100
    assert status["html_path"] == "/path/to/html"
    assert status["tutorial_data"] == tutorial_data


def test_error_job():
    job_id = "test-job-4"
    manager = StatusManager(job_id)

    manager.error("Something went wrong")

    status = manager.get_status()
    assert status["status"] == "error"
    assert status["message"] == "Something went wrong"
    assert status["progress"] == 0


def test_job_exists():
    job_id = "test-job-5"
    manager = StatusManager(job_id)
    manager.update("pending", 0)

    assert StatusManager.job_exists(job_id)
    assert not StatusManager.job_exists("other-job")
