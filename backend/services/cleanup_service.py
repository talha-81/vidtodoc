# Cleanup Service - Manages old job and file cleanup

import shutil
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from core.config import settings
from core.database import SessionLocal
from models import Job, JobStatus
from repositories import JobRepository
from utils.logger import logger


class CleanupService:
    """Service for cleaning up old jobs and files"""

    @staticmethod
    def cleanup_old_jobs(db: Session, days_old: int = 30) -> int:
        """
        Delete jobs older than specified days

        Args:
            db: Database session
            days_old: Delete jobs older than this many days

        Returns:
            Number of deleted jobs
        """
        deleted_count = JobRepository.delete_old_jobs(db, days_old)
        logger.info(f"Cleaned up {deleted_count} old jobs")
        return deleted_count

    @staticmethod
    def cleanup_old_files(days_old: int = 30) -> int:
        """
        Delete job directories older than specified days

        Args:
            days_old: Delete directories older than this many days

        Returns:
            Number of deleted directories
        """
        try:
            jobs_dir = settings.JOBS_DIR
            if not jobs_dir.exists():
                return 0

            cutoff_date = datetime.now() - timedelta(days=days_old)
            deleted_count = 0

            for job_dir in jobs_dir.iterdir():
                if not job_dir.is_dir():
                    continue

                # Check directory modification time
                dir_mtime = datetime.fromtimestamp(job_dir.stat().st_mtime)

                if dir_mtime < cutoff_date:
                    try:
                        shutil.rmtree(job_dir)
                        deleted_count += 1
                        logger.info(f"Deleted old job directory: {job_dir.name}")
                    except Exception as e:
                        logger.error(f"Error deleting directory {job_dir}: {e}")

            logger.info(f"Cleaned up {deleted_count} old job directories")
            return deleted_count
        except Exception as e:
            logger.error(f"Error in cleanup_old_files: {e}")
            return 0

    @staticmethod
    def cleanup_all(days_old: int = 30) -> dict:
        """
        Cleanup both database records and files

        Args:
            days_old: Delete items older than this many days

        Returns:
            Dictionary with cleanup statistics
        """
        db = SessionLocal()
        try:
            jobs_deleted = CleanupService.cleanup_old_jobs(db, days_old)
            files_deleted = CleanupService.cleanup_old_files(days_old)

            result = {
                "jobs_deleted": jobs_deleted,
                "directories_deleted": files_deleted,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

            logger.info(f"Cleanup complete: {result}")
            return result
        finally:
            db.close()

    @staticmethod
    def cleanup_failed_jobs(db: Session, days_old: int = 7) -> int:
        """
        Delete failed jobs older than specified days

        Args:
            db: Database session
            days_old: Delete failed jobs older than this many days

        Returns:
            Number of deleted jobs
        """
        try:
            cutoff_date = datetime.now(timezone.utc) - timedelta(days=days_old)

            deleted = (
                db.query(Job)
                .filter(Job.status == JobStatus.FAILED, Job.created_at < cutoff_date)
                .delete()
            )

            db.commit()
            logger.info(f"Deleted {deleted} old failed jobs")
            return deleted
        except Exception as e:
            db.rollback()
            logger.error(f"Error deleting failed jobs: {e}")
            return 0
