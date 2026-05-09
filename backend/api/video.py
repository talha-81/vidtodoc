# Video processing routes

import uuid
from fastapi import APIRouter, BackgroundTasks, Depends, Request, HTTPException, status
from sqlalchemy.orm import Session

from core.database import get_db
from core.security_validators import validate_youtube_url
from models.schemas import VideoRequest, JobResponse
from models.user import User
from repositories import JobRepository
from middleware.rate_limit import limiter
from api.deps_quota import check_quota
from utils.logger import logger
from services.tutorial_processor import TutorialProcessor
from services.ai_service import AIService
from core.config import settings
from core.encryption import EncryptionService
from core.exceptions import JobNotFoundException
from models.user_ai_settings import UserAISettings

router = APIRouter()


@router.post("/process", response_model=JobResponse)
@limiter.limit(settings.RATE_LIMIT_PRO)
async def process_video(
    request: Request,
    video_request: VideoRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_quota),
):
    """
    Start video processing

    Args:
        request: Video request with YouTube URL
        background_tasks: FastAPI background tasks
        db: Database session
        current_user: Current authenticated user

    Returns:
        Job ID and status message
    """
    # Validate YouTube URL format and length
    validated_url = validate_youtube_url(video_request.youtube_url)

    # Create job in database with user association
    job = JobRepository.create_job(db, validated_url, current_user.id)

    # Check if user has custom AI settings (API key) to bypass quota
    user_settings = (
        db.query(UserAISettings)
        .filter(UserAISettings.user_id == current_user.id)
        .first()
    )
    has_custom_key = user_settings and user_settings.use_custom_key

    if not has_custom_key:
        # Increment user quota only if using system key
        current_user.monthly_request_count += 1
        db.commit()
    else:
        # Pre-emptively validate custom key to avoid background failure
        try:
            decrypted_key = EncryptionService().decrypt(
                user_settings.openai_api_key_encrypted
            )
            # This logic now raises an exception on failure
            AIService.validate_api_key(decrypted_key, user_settings.openai_base_url)
        except ValueError:
            logger.error("Failed to decrypt custom API key for user quota bypass")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Your stored AI API key is invalid or corrupted. Please update your AI Settings.",
            )
        except Exception as e:
            logger.error(f"Custom key validation failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Your custom AI API key is invalid or unreachable ({str(e)}). Please check your AI Settings.",
            )

        logger.info(f"User {current_user.id} using custom API key - Quota bypassed")

    logger.info(f"Starting new job: {job.id} for URL: {validated_url}")

    # Start background processing
    background_tasks.add_task(
        process_video_task, validated_url, str(job.id), current_user.id
    )

    return JobResponse(job_id=str(job.id), message="Processing started")


@router.delete("/jobs/{job_id}", status_code=204)
async def delete_job(
    request: Request,
    job_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_quota),  # Use auth dependency
):
    """
    Delete a job and its associated data

    Args:
        job_id: Job identifier
        db: Database session
        current_user: Current authenticated user
    """
    try:
        # Validate job ID format
        try:
            job_uuid = uuid.UUID(job_id)
        except ValueError:
            raise JobNotFoundException(job_id)

        # Get job to check ownership
        job = JobRepository.get_job(db, job_uuid)
        if not job:
            raise JobNotFoundException(job_id)

        # Check ownership (allow admin to delete any)
        if job.user_id != current_user.id and not current_user.is_superuser:
            raise JobNotFoundException(job_id)  # Don't leak existence

        # Delete job
        if not JobRepository.delete_job(db, job_uuid):
            raise JobNotFoundException(job_id)

        logger.info(f"User {current_user.id} deleted job {job_id}")
        return None

    except JobNotFoundException:
        raise
    except Exception as e:
        logger.error(f"Error deleting job {job_id}: {e}")
        raise


def process_video_task(youtube_url: str, job_id: str, user_id: uuid.UUID):
    """
    Background task to process video

    Args:
        youtube_url: YouTube video URL
        job_id: Unique job identifier
        user_id: ID of the user owning the job
    """
    # Import SessionLocal here to avoid circular imports with dependency injection
    from core.database import SessionLocal

    # Create a new database session for this background task
    # This is separate from the request session to avoid conflicts
    db = SessionLocal()

    try:
        logger.info(f"Processing job {job_id}")

        # Create processor with database session for status updates
        processor = TutorialProcessor(youtube_url, job_id, db, user_id)
        processor.process()  # This handles: download -> transcribe -> analyze -> generate

        logger.info(f"Job {job_id} completed successfully")

    except Exception as e:
        # Catch all exceptions to ensure job is marked as failed in database
        logger.error(f"Job {job_id} failed: {e}")
        # Mark job as failed in database with error message for client retrieval
        JobRepository.fail_job(db, uuid.UUID(job_id), str(e))

        # QUOTA REFUND LOGIC
        # If job fails, we refund the quota credit
        try:
            job = JobRepository.get_job(db, uuid.UUID(job_id))
            if job:
                user = db.query(User).filter(User.id == job.user_id).first()
                if user and user.monthly_request_count > 0:
                    user.monthly_request_count -= 1
                    db.commit()
                    logger.info(
                        f"Refunded quota for user {user.username} due to job failure"
                    )
        except Exception as refund_error:
            logger.error(f"Failed to refund quota: {refund_error}")
    finally:
        # Always close the database session to avoid connection leaks
        db.close()
