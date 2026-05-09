# Job Repository - Database operations for Job model

from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import SQLAlchemyError
from typing import Optional, List
from datetime import datetime
import uuid

from models import Job, JobStatus
from utils.logger import logger


class JobRepository:
    """Repository for Job database operations"""

    @staticmethod
    def create_job(
        db: Session, youtube_url: str, user_id: Optional[uuid.UUID] = None
    ) -> Job:
        """
        Create a new job

        Args:
            db: Database session
            youtube_url: YouTube video URL
            user_id: Optional user ID

        Returns:
            Created Job instance
        """
        try:
            job = Job(
                youtube_url=youtube_url,
                user_id=user_id,
                status=JobStatus.PENDING,
                progress=0,
                message="Job created",
            )
            db.add(job)
            db.commit()
            db.refresh(job)
            logger.info(f"Created job {job.id} for URL: {youtube_url}")
            return job
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Error creating job: {e}")
            raise

    @staticmethod
    def get_job(db: Session, job_id: uuid.UUID) -> Optional[Job]:
        """
        Get job by ID

        Args:
            db: Database session
            job_id: Job UUID

        Returns:
            Job instance or None
        """
        return db.query(Job).filter(Job.id == job_id).first()

    @staticmethod
    def update_status(
        db: Session,
        job_id: uuid.UUID,
        status: JobStatus,
        progress: int,
        message: Optional[str] = None,
    ) -> Optional[Job]:
        """
        Update job status

        Args:
            db: Database session
            job_id: Job UUID
            status: New status
            progress: Progress percentage (0-100)
            message: Optional status message

        Returns:
            Updated Job instance or None
        """
        try:
            job = JobRepository.get_job(db, job_id)
            if not job:
                logger.warning(f"Job {job_id} not found for status update")
                return None

            job.status = status
            job.progress = progress
            if message:
                job.message = message

            db.commit()
            db.refresh(job)
            logger.info(f"Updated job {job_id}: {status.value} ({progress}%)")
            return job
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Error updating job status: {e}")
            raise

    @staticmethod
    def complete_job(
        db: Session,
        job_id: uuid.UUID,
        video_title: Optional[str] = None,
        video_duration: Optional[int] = None,
    ) -> Optional[Job]:
        """
        Mark job as completed

        Args:
            db: Database session
            job_id: Job UUID
            video_title: Video title
            video_duration: Video duration in seconds

        Returns:
            Updated Job instance or None
        """
        try:
            job = JobRepository.get_job(db, job_id)
            if not job:
                return None

            job.status = JobStatus.COMPLETED
            job.progress = 100
            job.message = "Processing completed"
            job.completed_at = datetime.utcnow()
            if video_title:
                job.video_title = video_title
            if video_duration:
                job.video_duration = video_duration

            db.commit()
            db.refresh(job)
            logger.info(f"Completed job {job_id}")
            return job
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Error completing job: {e}")
            raise

    @staticmethod
    def fail_job(db: Session, job_id: uuid.UUID, error_message: str) -> Optional[Job]:
        """
        Mark job as failed

        Args:
            db: Database session
            job_id: Job UUID
            error_message: Error description

        Returns:
            Updated Job instance or None
        """
        try:
            job = JobRepository.get_job(db, job_id)
            if not job:
                return None

            job.status = JobStatus.FAILED
            job.progress = 0
            job.message = "Processing failed"
            job.error_message = error_message

            db.commit()
            db.refresh(job)
            logger.error(f"Failed job {job_id}: {error_message}")
            return job
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Error failing job: {e}")
            raise

    @staticmethod
    def get_all_jobs(
        db: Session,
        user_id: Optional[uuid.UUID] = None,
        status: Optional[JobStatus] = None,
        limit: int = 100,
    ) -> List[Job]:
        """
        Get all jobs with optional filtering

        Args:
            db: Database session
            user_id: Optional filter by user
            status: Optional filter by status
            limit: Maximum number of results

        Returns:
            List of Job instances
        """
        query = db.query(Job)

        if user_id:
            query = query.filter(Job.user_id == user_id)
        if status:
            query = query.filter(Job.status == status)

        return (
            query.options(joinedload(Job.tutorial))
            .order_by(Job.created_at.desc())
            .limit(limit)
            .all()
        )

    @staticmethod
    def get_jobs_by_status(
        db: Session, status: JobStatus, limit: int = 100
    ) -> List[Job]:
        """
        Get jobs by status

        Args:
            db: Database session
            status: Job status to filter by
            limit: Maximum number of results

        Returns:
            List of Job instances
        """
        return JobRepository.get_all_jobs(db, status=status, limit=limit)

    @staticmethod
    def delete_old_jobs(db: Session, days_old: int = 30) -> int:
        """
        Delete jobs older than specified days

        Args:
            db: Database session
            days_old: Delete jobs older than this many days

        Returns:
            Number of deleted jobs
        """
        try:
            from datetime import timedelta

            cutoff_date = datetime.utcnow() - timedelta(days=days_old)

            deleted = db.query(Job).filter(Job.created_at < cutoff_date).delete()

            db.commit()
            logger.info(f"Deleted {deleted} old jobs")
            return deleted
        except SQLAlchemyError:
            raise

    @staticmethod
    def delete_job(db: Session, job_id: uuid.UUID) -> bool:
        """
        Delete a job

        Args:
            db: Database session
            job_id: Job UUID

        Returns:
            True if deleted, False if not found
        """
        try:
            job = JobRepository.get_job(db, job_id)
            if not job:
                return False

            db.delete(job)
            db.commit()
            logger.info(f"Deleted job {job_id}")
            return True
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Error deleting job: {e}")
            raise
