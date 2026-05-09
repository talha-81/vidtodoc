# Shared dependencies for API routes

import uuid
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from core.database import get_db
from core.exceptions import JobNotFoundException
from repositories import JobRepository
from models import Job


def validate_job_id(job_id: str) -> uuid.UUID:
    """
    Validate and convert job_id string to UUID

    Args:
        job_id: Job identifier string

    Returns:
        UUID object

    Raises:
        HTTPException: If job_id is invalid format
    """
    try:
        return uuid.UUID(job_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid job ID format")


def get_job_or_404(job_id: str, db: Session = Depends(get_db)) -> Job:
    """
    Get job from database or raise 404

    Args:
        job_id: Job identifier
        db: Database session

    Returns:
        Job object

    Raises:
        JobNotFoundException: If job not found
    """
    job_uuid = validate_job_id(job_id)
    job = JobRepository.get_job(db, job_uuid)
    if not job:
        raise JobNotFoundException(job_id)
    return job
