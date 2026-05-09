# Status management for processing jobs

from typing import Dict, Any, Optional

# Global processing status store
processing_status: Dict[str, Dict[str, Any]] = {}


class StatusManager:
    """Manages processing status for jobs"""

    def __init__(self, job_id: str):
        """
        Initialize status manager for a job

        Args:
            job_id: Unique job identifier
        """
        self.job_id = job_id

    def update(self, status: str, progress: int, message: Optional[str] = None):
        """
        Update job status

        Args:
            status: Status string (downloading, transcribing, completed, etc.)
            progress: Progress percentage (0-100)
            message: Optional status message
        """
        processing_status[self.job_id] = {"status": status, "progress": progress}

        if message:
            processing_status[self.job_id]["message"] = message

    def complete(self, html_path: str, tutorial_data: Dict[str, Any], job_dir: str):
        """
        Mark job as completed

        Args:
            html_path: Path to generated HTML file
            tutorial_data: Complete tutorial data
            job_dir: Job directory path
        """
        processing_status[self.job_id] = {
            "status": "completed",
            "progress": 100,
            "html_path": html_path,
            "tutorial_data": tutorial_data,
            "job_dir": job_dir,
        }

    def error(self, message: str):
        """
        Mark job as failed with error message

        Args:
            message: Error message
        """
        processing_status[self.job_id] = {
            "status": "error",
            "message": message,
            "progress": 0,
        }

    def get_status(self) -> Optional[Dict[str, Any]]:
        """
        Get current status for the job

        Returns:
            Status dictionary or None if job doesn't exist
        """
        return processing_status.get(self.job_id)

    @staticmethod
    def job_exists(job_id: str) -> bool:
        """
        Check if job exists

        Args:
            job_id: Job identifier

        Returns:
            True if job exists, False otherwise
        """
        return job_id in processing_status

    @staticmethod
    def get_all_jobs() -> Dict[str, Dict[str, Any]]:
        """
        Get all job statuses

        Returns:
            Dictionary of all job statuses
        """
        return processing_status.copy()

    @staticmethod
    def cleanup_job(job_id: str):
        """
        Remove job from status tracking

        Args:
            job_id: Job identifier to remove
        """
        if job_id in processing_status:
            del processing_status[job_id]
