# Download routes for images and PDFs

import re
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from pathlib import Path  # noqa: F401

from core.config import settings
from core.database import get_db
from core.exceptions import (
    JobNotFoundException,
    TutorialNotFoundException,
    InvalidJobStatusException,
    FileNotFoundException,
)
from models import JobStatus
from models.user import User
from repositories import JobRepository, TutorialRepository
from services.pdf_generator import PDFGenerator
from api.dependencies import validate_job_id
from api.deps import get_current_active_user
from utils.logger import logger

router = APIRouter()


@router.get("/image/{job_id}/{filename}")
async def get_image(
    job_id: str,
    filename: str,
    db: Session = Depends(get_db),
):
    """
    Serve image files (public endpoint for browser img tags)

    Security: Validates job exists before serving images.
    This prevents random access while allowing browser img tags to work.

    Args:
        job_id: Job identifier
        filename: Image filename
        db: Database session

    Returns:
        Image file response

    Raises:
        JobNotFoundException: If job doesn't exist
        FileNotFoundException: If image file doesn't exist
    """
    # Validate job exists (security check)
    job_uuid = validate_job_id(job_id)
    job = JobRepository.get_job(db, job_uuid)
    if not job:
        raise JobNotFoundException(job_id)

    # Construct image path
    image_path = settings.JOBS_DIR / job_id / "frames" / filename

    # Validate file exists
    if not image_path.exists():
        raise FileNotFoundException(str(image_path), job_id)

    return FileResponse(image_path, media_type="image/jpeg")


@router.get("/download-pdf/{job_id}")
async def download_pdf(
    job_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Generate and download tutorial as PDF with proper streaming and headers

    Args:
        job_id: Job identifier
        db: Database session

    Returns:
        FileResponse with PDF file
    """
    logger.info(f"PDF download request for job: {job_id}")

    job_uuid = validate_job_id(job_id)
    job = JobRepository.get_job(db, job_uuid)
    if not job:
        raise JobNotFoundException(job_id)

    if job.status != JobStatus.COMPLETED:
        logger.error(f"Tutorial not ready: {job.status}")
        raise InvalidJobStatusException(
            job_id=job_id,
            current_status=job.status.value,
            expected_status=JobStatus.COMPLETED.value,
        )

    try:
        tutorial = TutorialRepository.get_tutorial_by_job(db, job_uuid)
        if not tutorial:
            raise TutorialNotFoundException(job_id)

        # Build tutorial data for PDF generation
        tutorial_data = {
            "title": tutorial.title,
            "introduction": tutorial.description,  # PDF expects 'introduction'
            "description": tutorial.description,
            "summary": tutorial.summary,
            "transcript": tutorial.transcript,
            "youtube_url": job.youtube_url,  # Add YouTube URL for PDF links
            "steps": [
                {
                    "step_number": step.step_number,
                    "timestamp": step.timestamp,
                    "timestamp_seconds": step.timestamp_seconds,  # For clickable links
                    "title": step.title,
                    "explanation": step.description,  # PDF expects 'explanation'
                    "frame": str(
                        settings.JOBS_DIR
                        / job_id
                        / "frames"
                        / Path(step.image_path).name
                    )
                    if step.image_path
                    else "",  # PDF expects 'frame' with full path
                }
                for step in tutorial.steps
            ],
        }

        job_dir = settings.JOBS_DIR / job_id

        # Generate PDF
        pdf_path = PDFGenerator.generate(tutorial_data, job_dir)

        # Verify PDF exists and is not empty
        if not pdf_path.exists():
            raise FileNotFoundException(str(pdf_path), job_id)

        file_size = pdf_path.stat().st_size
        if file_size == 0:
            raise Exception("PDF file is empty")

        # Get title for filename
        title = tutorial.title
        # Sanitize filename
        safe_title = re.sub(r"[^\w\s-]", "", title).strip().replace(" ", "_")
        filename = f"{safe_title}.pdf"

        logger.info(f"Sending PDF ({file_size} bytes) to client as {filename}")

        # Use FileResponse which automatically handles file closing
        return FileResponse(
            path=pdf_path,
            media_type="application/pdf",
            filename=filename,
            headers={
                "Cache-Control": "no-cache",
                "Access-Control-Expose-Headers": "Content-Disposition",
            },
        )

    except (
        JobNotFoundException,
        TutorialNotFoundException,
        InvalidJobStatusException,
        FileNotFoundException,
    ):
        raise
    except Exception as e:
        logger.error(f"Error generating PDF: {e}")
        raise HTTPException(status_code=500, detail=str(e))
