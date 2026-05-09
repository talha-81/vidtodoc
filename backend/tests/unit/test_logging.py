import json
import logging
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch
from pathlib import Path
from main import app
from utils.logger import CustomJsonFormatter, setup_logger

client = TestClient(app)


def test_json_formatter():
    formatter = CustomJsonFormatter("%(timestamp)s %(level)s %(name)s %(message)s")
    record = logging.LogRecord(
        name="test_logger",
        level=logging.INFO,
        pathname="test.py",
        lineno=10,
        msg="test message",
        args=(),
        exc_info=None,
    )
    formatted = formatter.format(record)
    log_dict = json.loads(formatted)

    assert log_dict["message"] == "test message"
    assert log_dict["level"] == "INFO"
    assert "timestamp" in log_dict
    assert log_dict["name"] == "test_logger"


@patch("middleware.logging.logger")
def test_logging_middleware(mock_logger):
    # Test request ID generation and logging
    response = client.get("/health")
    assert response.status_code == 200
    assert "X-Request-ID" in response.headers

    # Verify logger was called
    assert mock_logger.info.call_count >= 2  # Incoming Request + Request Completed

    # Check extraction of extra fields
    call_args_list = mock_logger.info.call_args_list

    # Check "Incoming Request" log
    incoming_call = call_args_list[0]
    assert incoming_call[0][0] == "Incoming Request"
    extra_data = incoming_call[1]["extra"]
    assert "request_id" in extra_data
    assert extra_data["path"] == "/health"
    assert extra_data["method"] == "GET"

    # Check "Request Completed" log
    completed_call = call_args_list[1]
    assert completed_call[0][0] == "Request Completed"
    extra_data_completed = completed_call[1]["extra"]
    assert "request_id" in extra_data_completed
    assert extra_data_completed["status_code"] == 200
    assert "process_time" in extra_data_completed


def test_logging_middleware_propagates_request_id():
    request_id = "test-request-id-123"
    response = client.get("/health", headers={"X-Request-ID": request_id})
    assert response.headers["X-Request-ID"] == request_id


def test_setup_logger():
    # Test logger configuration
    with patch("logging.getLogger") as mock_get_logger:
        mock_logger_instance = MagicMock()
        mock_logger_instance.handlers = []
        mock_get_logger.return_value = mock_logger_instance

        setup_logger(name="test_setup", log_dir=None)

        mock_logger_instance.setLevel.assert_called_with(logging.INFO)
        assert mock_logger_instance.addHandler.called


def test_setup_logger_permission_error():
    # Test logger fallback when file permission error occurs
    with (
        patch("logging.getLogger") as mock_get_logger,
        patch("utils.logger.RotatingFileHandler") as mock_handler,
        patch("sys.stderr") as mock_stderr,
    ):
        mock_logger_instance = MagicMock()
        mock_logger_instance.handlers = []
        mock_get_logger.return_value = mock_logger_instance

        # Simulate PermissionError when creating handler
        mock_handler.side_effect = PermissionError("Permission denied")

        # Setup logger with a dummy path
        log_dir = Path("/app/logs")
        setup_logger(name="test_logger", log_dir=log_dir)

        # Verify handler was attempted
        assert mock_handler.called

        # Verify warning was printed to stderr
        assert mock_stderr.write.called
        assert (
            "WARNING: Could not set up file logging"
            in mock_stderr.write.call_args[0][0]
        )

        # Verify console handler was still added (1 call for console handler)
        # Note: If file handler succeeded, it would be 2 calls. Here we expect only 1 (console).
        assert mock_logger_instance.addHandler.call_count == 1
