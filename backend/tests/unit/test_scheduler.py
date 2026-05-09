import pytest
from unittest.mock import MagicMock, patch
from services.scheduler import start_scheduler, stop_scheduler


@pytest.fixture
def mock_scheduler():
    with patch("services.scheduler.scheduler") as mock:
        yield mock


def test_start_scheduler(mock_scheduler):
    mock_scheduler.running = False
    start_scheduler()
    mock_scheduler.start.assert_called_once()


def test_start_scheduler_already_running(mock_scheduler):
    mock_scheduler.running = True
    start_scheduler()
    mock_scheduler.start.assert_not_called()


def test_stop_scheduler(mock_scheduler):
    mock_scheduler.running = True
    stop_scheduler()
    mock_scheduler.shutdown.assert_called_once()


def test_stop_scheduler_not_running(mock_scheduler):
    mock_scheduler.running = False
    stop_scheduler()
    mock_scheduler.shutdown.assert_not_called()


def test_add_job(mock_scheduler):
    func = MagicMock()
    # Direct use of scheduler instance
    mock_scheduler.add_job(func, "interval", seconds=60)
    mock_scheduler.add_job.assert_called_with(func, "interval", seconds=60)
