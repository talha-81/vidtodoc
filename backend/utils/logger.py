# Logging utility for the application

import logging
import sys
from pathlib import Path
from datetime import datetime, timezone
from logging.handlers import RotatingFileHandler
from pythonjsonlogger import jsonlogger


class CustomJsonFormatter(jsonlogger.JsonFormatter):
    def add_fields(self, log_record, record, message_dict):
        super(CustomJsonFormatter, self).add_fields(log_record, record, message_dict)
        if not log_record.get("timestamp"):
            # Use ISO 8601 format with timezone
            log_record["timestamp"] = datetime.now(timezone.utc).isoformat()
        if log_record.get("level"):
            log_record["level"] = log_record["level"].upper()
        else:
            log_record["level"] = record.levelname


def setup_logger(
    name: str = "youtube_tutorial", log_dir: Path = None
) -> logging.Logger:
    """
    Setup application logger with JSON formatting and rotation

    Args:
        name: Logger name
        log_dir: Directory to store log files

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # Avoid duplicate handlers
    if logger.handlers:
        return logger

    # JSON Formatter
    formatter = CustomJsonFormatter("%(timestamp)s %(level)s %(name)s %(message)s")

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File handler (with rotation)
    if log_dir:
        try:
            log_dir.mkdir(exist_ok=True, parents=True)
            # Simplify log filename to avoid date duplication in filename since rotation handles it
            log_file = log_dir / f"{name}.log"

            # Rotate after 10MB, keep 5 backups
            file_handler = RotatingFileHandler(
                log_file, maxBytes=10 * 1024 * 1024, backupCount=5
            )
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        except (PermissionError, OSError) as e:
            # Fallback to console if we can't write to the log file (common in Docker/permissions issues)
            # We use the existing console handler or a direct print to ensure this warning is seen
            sys.stderr.write(f"WARNING: Could not set up file logging: {e}\n")

    return logger


# Create default logger
# Ensure log directory exists relative to project root if possible, or use default
try:
    BASE_DIR = Path(__file__).resolve().parent.parent
    DEFAULT_LOG_DIR = BASE_DIR / "logs"
except Exception:
    DEFAULT_LOG_DIR = None

logger = setup_logger(log_dir=DEFAULT_LOG_DIR)
