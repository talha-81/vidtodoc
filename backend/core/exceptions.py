# Custom Exceptions for the Application

from typing import Optional


class AppException(Exception):
    """Base exception for application-specific errors"""

    def __init__(self, message: str, details: Optional[dict] = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class JobNotFoundException(AppException):
    """Raised when a job is not found in the database"""

    def __init__(self, job_id: str):
        super().__init__(message=f"Job not found: {job_id}", details={"job_id": job_id})


class TutorialNotFoundException(AppException):
    """Raised when a tutorial is not found for a job"""

    def __init__(self, job_id: str):
        super().__init__(
            message=f"Tutorial not found for job: {job_id}", details={"job_id": job_id}
        )


class ProcessingException(AppException):
    """Raised when video/tutorial processing fails"""

    def __init__(self, message: str, job_id: Optional[str] = None):
        details = {"job_id": job_id} if job_id else {}
        super().__init__(message=message, details=details)


class InvalidJobStatusException(AppException):
    """Raised when a job is in an invalid status for the requested operation"""

    def __init__(self, job_id: str, current_status: str, expected_status: str):
        super().__init__(
            message=f"Job {job_id} is in status '{current_status}', expected '{expected_status}'",
            details={
                "job_id": job_id,
                "current_status": current_status,
                "expected_status": expected_status,
            },
        )


class FileNotFoundException(AppException):
    """Raised when a required file is not found"""

    def __init__(self, file_path: str, job_id: Optional[str] = None):
        details = {"file_path": file_path}
        if job_id:
            details["job_id"] = job_id
        super().__init__(message=f"File not found: {file_path}", details=details)


class VideoDownloadException(AppException):
    """Raised when video download fails"""

    def __init__(self, url: str, reason: str):
        super().__init__(
            message=f"Failed to download video: {reason}",
            details={"url": url, "reason": reason},
        )


class AIServiceException(AppException):
    """Raised when AI service (OpenAI) fails"""

    def __init__(self, message: str, service: str = "OpenAI"):
        super().__init__(
            message=f"{service} error: {message}", details={"service": service}
        )
