"""
Admin endpoints for system maintenance and monitoring
"""

from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List
from datetime import datetime, timedelta
import math

from api.deps import get_db, get_current_active_user
from core.security_validators import validate_uuid, validate_tier
from models.user import User
from models.job import Job, JobStatus
from models.schemas import (
    UserResponse,
    UserList,
    UserAdminUpdate,
    SystemMetrics,
    QueueStatus,
    HealthResponse,
    ErrorLog,
)
from services.token_cleanup import cleanup_expired_tokens, cleanup_revoked_tokens

router = APIRouter(prefix="/admin", tags=["admin"])


async def get_current_superuser(
    current_user: User = Depends(get_current_active_user),
) -> User:
    """Dependency to check if current user is a superuser"""
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="The user doesn't have enough privileges",
        )
    return current_user


@router.get("/users", response_model=UserList)
def list_users(
    response: Response,
    page: int = 1,
    size: int = 20,
    search: str = "",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_superuser),
):
    """
    List all users (Admin only)
    """
    query = db.query(User)

    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            (User.email.ilike(search_filter)) | (User.username.ilike(search_filter))
        )

    total = query.count()
    skip = (page - 1) * size
    users = query.order_by(User.created_at.desc()).offset(skip).limit(size).all()

    print(f"ADMIN: Returning {len(users)} users for page {page}")
    for u in users:
        print(f"ADMIN: User {u.username}, is_active={u.is_active}, id={u.id}")

    # Set headers directly on the response parameter
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"

    # Calculate total pages
    pages = math.ceil(total / size) if size > 0 else 0

    return {"users": users, "total": total, "page": page, "size": size, "pages": pages}


@router.get("/users/{user_id}", response_model=UserResponse)
def get_user_detail(
    user_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_superuser),
):
    """
    Get user details (Admin only)
    """
    # Validate UUID format
    validated_id = validate_uuid(user_id, "user_id")

    user = db.query(User).filter(User.id == validated_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    return user


@router.put("/users/{user_id}", response_model=UserResponse)
def update_user_status(
    user_id: str,
    update_data: UserAdminUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_superuser),
):
    """
    Update user status/role (Admin only)
    """
    # Validate UUID format
    validated_id = validate_uuid(user_id, "user_id")

    user = db.query(User).filter(User.id == validated_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    # Prevent managing self (removing superuser) to avoid lockout
    if str(user.id) == str(current_user.id) and update_data.is_superuser is False:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot remove superuser status from self",
        )

    print(f"ADMIN: Updating user {user.username} ({user_id}) - Data: {update_data}")

    if update_data.is_active is not None:
        print(
            f"ADMIN: Changing is_active from {user.is_active} to {update_data.is_active}"
        )
        user.is_active = update_data.is_active

    if update_data.is_superuser is not None:
        user.is_superuser = update_data.is_superuser

    if update_data.tier is not None:
        validated_tier = validate_tier(update_data.tier)
        user.tier = validated_tier

    db.commit()
    db.refresh(user)
    print(
        f"ADMIN: User {user.username} updated successfully. New is_active: {user.is_active}"
    )
    return user


@router.get("/metrics", response_model=SystemMetrics)
def get_system_metrics(
    period: str = "all",  # "today", "week", "month", "all"
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_superuser),
):
    """
    Get system-wide metrics (Admin only)
    """
    now = datetime.utcnow()
    start_date = None

    if period == "today":
        start_date = now - timedelta(days=1)
    elif period == "week":
        start_date = now - timedelta(days=7)
    elif period == "month":
        start_date = now - timedelta(days=30)

    # Base queries for Users and Jobs
    user_query = db.query(User)
    job_query = db.query(Job)

    if start_date:
        user_query = user_query.filter(User.created_at >= start_date)
        job_query = job_query.filter(Job.created_at >= start_date)

    total_users_in_period = user_query.count()
    total_users_absolute = db.query(User).count()

    total_jobs = job_query.count()

    # Calculate video stats for period
    completed_jobs_query = job_query.filter(Job.status == JobStatus.COMPLETED)
    completed_jobs = completed_jobs_query.all()
    total_videos = len(completed_jobs)
    total_duration = sum((job.video_duration or 0) for job in completed_jobs) / 60.0

    total_errors = job_query.filter(Job.status == JobStatus.FAILED).count()

    # Queue status
    # For active states (PENDING, PROCESSING), we show GLOBAL status regardless of period
    # because these represent current system load.
    pending = db.query(Job).filter(Job.status == JobStatus.PENDING).count()
    processing = db.query(Job).filter(Job.status == JobStatus.PROCESSING).count()

    # For historical states (COMPLETED, FAILED), we show metrics for the selected period
    completed = job_query.filter(Job.status == JobStatus.COMPLETED).count()
    failed = job_query.filter(Job.status == JobStatus.FAILED).count()

    queue_status = QueueStatus(
        pending=pending,
        processing=processing,
        completed=completed,
        failed=failed,
        total_active=pending + processing,
    )

    # Calculate active users in period
    active_start = start_date or (now - timedelta(days=1))

    updated_users = db.query(User.id).filter(
        User.is_active.is_(True), User.updated_at >= active_start
    )
    job_users = db.query(Job.user_id).filter(Job.created_at >= active_start)

    active_users_count = (
        db.query(User).filter(User.id.in_(updated_users.union(job_users))).count()
    )

    return SystemMetrics(
        total_users=total_users_in_period if start_date else total_users_absolute,
        active_users=db.query(User).filter(User.is_active.is_(True)).count(),
        daily_active_users=active_users_count,
        total_jobs=total_jobs,
        total_videos_processed=total_videos,
        total_duration_minutes=total_duration,
        total_errors=total_errors,
        queue_status=queue_status,
    )


@router.get("/queue-status", response_model=QueueStatus)
def get_queue_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_superuser),
):
    """
    Get specific queue status (Admin only)
    """
    pending = db.query(Job).filter(Job.status == JobStatus.PENDING).count()
    processing = db.query(Job).filter(Job.status == JobStatus.PROCESSING).count()
    completed = db.query(Job).filter(Job.status == JobStatus.COMPLETED).count()
    failed = db.query(Job).filter(Job.status == JobStatus.FAILED).count()

    return QueueStatus(
        pending=pending,
        processing=processing,
        completed=completed,
        failed=failed,
        total_active=pending + processing,
    )


@router.get("/health", response_model=HealthResponse)
def health_check(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_superuser),
):
    """
    System health check (Admin only in this context)
    """
    # Verify DB connection
    try:
        db.execute(text("SELECT 1"))
        status_msg = "healthy"
    except Exception:
        status_msg = "unhealthy_db_connection"

    return {"status": status_msg}


@router.post("/cleanup-tokens")
async def manual_token_cleanup(
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db),
):
    """
    Manually trigger token cleanup (admin only).

    Removes:
    - Expired refresh tokens
    - Expired blacklist entries
    - Old revoked tokens (>30 days)

    Args:
        current_user: Current authenticated user
        db: Database session

    Returns:
        Cleanup statistics

    Raises:
        HTTPException: If user is not a superuser
    """
    try:
        # Run cleanup operations
        stats = cleanup_expired_tokens(db)
        revoked_count = cleanup_revoked_tokens(db, days_old=30)
        stats["old_revoked_tokens_deleted"] = revoked_count

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Cleanup failed: {str(e)}",
        )


@router.get("/errors", response_model=List[ErrorLog])
def get_error_logs(
    limit: int = 50,
    level: str = "ERROR",
    current_user: User = Depends(get_current_superuser),
):
    """
    Get recent error logs from the log file (Admin only)
    """
    import json
    from pathlib import Path

    log_file = Path(__file__).resolve().parent.parent / "logs" / "youtube_tutorial.log"

    if not log_file.exists():
        return []

    logs = []
    try:
        # Read file in reverse roughly (for simple implementation reading all is fine for now as logs rotate)
        with open(log_file, "r", encoding="utf-8") as f:
            lines = f.readlines()

        for line in reversed(lines):
            try:
                log_entry = json.loads(line)
                # Filter by level if needed (simple string comparison for now)
                if level == "ERROR" and log_entry.get("level") not in [
                    "ERROR",
                    "CRITICAL",
                ]:
                    continue

                logs.append(
                    ErrorLog(
                        timestamp=log_entry.get("timestamp", ""),
                        level=log_entry.get("level", ""),
                        message=log_entry.get("message", ""),
                        logger_name=log_entry.get("name"),
                    )
                )

                if len(logs) >= limit:
                    break
            except json.JSONDecodeError:
                continue

        return logs
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to read logs: {str(e)}",
        )
