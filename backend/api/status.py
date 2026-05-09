# Status and tutorial retrieval routes

import uuid  # noqa: F401
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import HTMLResponse, JSONResponse
from sqlalchemy.orm import Session
from pathlib import Path

from core.database import get_db
from core.exceptions import (
    JobNotFoundException,
    TutorialNotFoundException,
    InvalidJobStatusException,
)
from models import JobStatus
from models.user import User
from repositories import JobRepository, TutorialRepository
from api.dependencies import validate_job_id
from api.deps import get_current_active_user
from utils.logger import logger  # noqa: F401

router = APIRouter()


@router.get("/status/{job_id}")
async def get_status(
    job_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Get processing status for a job

    Args:
        job_id: Job identifier
        db: Database session

    Returns:
        Current job status
    """
    job_uuid = validate_job_id(job_id)
    job = JobRepository.get_job(db, job_uuid)
    if not job:
        raise JobNotFoundException(job_id)

    return {
        "status": job.status.value,
        "progress": job.progress,
        "message": job.message,
        "error": job.error_message,
        "video_title": job.video_title,
        "created_at": job.created_at.isoformat() if job.created_at else None,
        "completed_at": job.completed_at.isoformat() if job.completed_at else None,
    }


@router.get("/tutorial/{job_id}")
async def get_tutorial(
    job_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Get tutorial HTML

    Args:
        job_id: Job identifier
        db: Database session

    Returns:
        HTML response with tutorial
    """
    job_uuid = validate_job_id(job_id)
    job = JobRepository.get_job(db, job_uuid)
    if not job:
        raise JobNotFoundException(job_id)

    if job.status != JobStatus.COMPLETED:
        raise InvalidJobStatusException(
            job_id=job_id,
            current_status=job.status.value,
            expected_status=JobStatus.COMPLETED.value,
        )

    tutorial = TutorialRepository.get_tutorial_by_job(db, job_uuid)
    if not tutorial:
        raise TutorialNotFoundException(job_id)

    html_path = Path(tutorial.html_path)
    if not html_path.exists():
        raise HTTPException(status_code=404, detail="Tutorial HTML not found")

    with open(html_path, "r", encoding="utf-8") as f:
        html_content = f.read()

    return HTMLResponse(content=html_content)


@router.get("/tutorial-data/{job_id}")
async def get_tutorial_data(
    job_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Get tutorial data as JSON

    Args:
        job_id: Job identifier
        db: Database session

    Returns:
        Tutorial data in JSON format
    """
    job_uuid = validate_job_id(job_id)
    job = JobRepository.get_job(db, job_uuid)
    if not job:
        raise JobNotFoundException(job_id)

    if job.status != JobStatus.COMPLETED:
        raise InvalidJobStatusException(
            job_id=job_id,
            current_status=job.status.value,
            expected_status=JobStatus.COMPLETED.value,
        )

    tutorial = TutorialRepository.get_tutorial_by_job(db, job_uuid)
    if not tutorial:
        raise TutorialNotFoundException(job_id)

    # Build tutorial data with steps
    tutorial_data = {
        "title": tutorial.title,
        "description": tutorial.description,
        "summary": tutorial.summary,
        "transcript": tutorial.transcript,
        "total_steps": tutorial.total_steps,
        "steps": [
            {
                "step_number": step.step_number,
                "timestamp": step.timestamp,
                "timestamp_seconds": step.timestamp_seconds,
                "title": step.title,
                "description": step.description,
                "image_path": step.image_path,
            }
            for step in tutorial.steps
        ],
    }

    return JSONResponse(content=tutorial_data)
