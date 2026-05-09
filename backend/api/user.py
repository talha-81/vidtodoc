"""
User management endpoints for profile and statistics
"""

from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from api.deps import get_db, get_current_active_user
from core.security_validators import (
    validate_email,
    validate_username,
    validate_tier,
    validate_pagination,
    validate_sort_order,
    sanitize_search_query,
)
from models.user import User
from models.job import Job, JobStatus
from models.user_ai_settings import UserAISettings
from models.schemas import (
    UserResponse,
    UserProfileUpdate,
    UserStatsResponse,
    AnalyticsResponse,
    TierUpdate,
    UserAISettingsUpdate,
    UserAISettingsResponse,
)
from core.encryption import EncryptionService
from services.ai_service import AIService
from services.user_service import UserService
from middleware.rate_limit import limiter  # noqa: F401


router = APIRouter(prefix="/user")


@router.get("/profile", response_model=UserResponse)
@limiter.limit("10/minute")
async def get_user_profile(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """
    Get current user's profile information.

    Args:
        request: FastAPI request object (required for rate limiting)
        current_user: Current authenticated user
        db: Database session

    Returns:
        User profile data

    Raises:
        HTTPException: If user is not authenticated
    """
    # Check for custom AI settings to determine unlimited status
    user_settings = (
        db.query(UserAISettings)
        .filter(UserAISettings.user_id == current_user.id)
        .first()
    )
    is_unlimited = user_settings is not None and user_settings.use_custom_key

    # Create response object and set is_unlimited
    response = UserResponse.model_validate(current_user)
    response.is_unlimited = is_unlimited
    return response


@router.put("/profile", response_model=UserResponse)
@limiter.limit("5/minute")
async def update_user_profile(
    request: Request,
    profile_update: UserProfileUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """
    Update current user's profile information.

    Args:
        request: FastAPI request object (required for rate limiting)
        profile_update: Profile fields to update
        current_user: Current authenticated user
        db: Database session

    Returns:
        Updated user profile data

    Raises:
        HTTPException: If email/username already exists or validation fails
    """
    # Check if at least one field is provided
    if (
        profile_update.email is None
        and profile_update.username is None
        and profile_update.full_name is None
        and profile_update.role is None
        and profile_update.referral_source is None
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one field must be provided for update",
        )

    # Check for duplicate email if email is being updated
    if profile_update.email is not None:
        validated_email = validate_email(profile_update.email)
        existing_user = (
            db.query(User)
            .filter(User.email == validated_email, User.id != current_user.id)
            .first()
        )
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )
        current_user.email = validated_email

    # Check for duplicate username if username is being updated
    if profile_update.username is not None:
        validated_username = validate_username(profile_update.username)
        existing_user = (
            db.query(User)
            .filter(User.username == validated_username, User.id != current_user.id)
            .first()
        )
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken",
            )
        current_user.username = validated_username

    # Update profile fields if provided
    if profile_update.full_name is not None:
        current_user.full_name = profile_update.full_name

    # Update role if provided
    if profile_update.role is not None:
        current_user.role = profile_update.role

    # Update referral source if provided
    if profile_update.referral_source is not None:
        current_user.referral_source = profile_update.referral_source

    # Save changes
    try:
        db.commit()
        db.refresh(current_user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Profile update failed",
        )

    # Check for custom AI settings to determine unlimited status
    is_unlimited = UserService.is_user_unlimited(db, current_user.id)

    # Create response object and set is_unlimited
    response = UserResponse.model_validate(current_user)
    response.is_unlimited = is_unlimited
    return response


@router.post("/upgrade", response_model=UserResponse)
@limiter.limit("5/minute")
async def upgrade_user_tier(
    request: Request,
    tier_update: TierUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """
    Upgrade (or change) user tier.

    Args:
        request: FastAPI request object (required for rate limiting)
        tier_update: New tier information
        current_user: Current authenticated user
        db: Database session

    Returns:
        Updated user profile
    """
    # Validate tier value
    validated_tier = validate_tier(tier_update.tier)

    current_user.tier = validated_tier

    try:
        db.commit()
        db.refresh(current_user)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update tier",
        )

    # Check for custom AI settings to determine unlimited status
    is_unlimited = UserService.is_user_unlimited(db, current_user.id)

    # Create response object and set is_unlimited
    response = UserResponse.model_validate(current_user)
    response.is_unlimited = is_unlimited
    return response


@router.get("/stats", response_model=UserStatsResponse)
@limiter.limit("10/minute")
async def get_user_stats(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """
    Get current user's statistics.

    Args:
        request: FastAPI request object (required for rate limiting)
        current_user: Current authenticated user
        db: Database session

    Returns:
        User statistics including job counts and video duration

    Raises:
        HTTPException: If user is not authenticated
    """
    # Optimized query: Get all stats in a single database query using conditional aggregations
    from sqlalchemy import case

    stats_result = (
        db.query(
            func.count(Job.id).label("total_jobs"),
            func.sum(case((Job.status == JobStatus.COMPLETED, 1), else_=0)).label(
                "completed_jobs"
            ),
            func.sum(case((Job.status == JobStatus.FAILED, 1), else_=0)).label(
                "failed_jobs"
            ),
            func.coalesce(
                func.sum(
                    case(
                        (Job.status == JobStatus.COMPLETED, Job.video_duration), else_=0
                    )
                ),
                0,
            ).label("total_duration_seconds"),
        )
        .filter(Job.user_id == current_user.id)
        .first()
    )

    # Extract stats from result
    total_jobs = stats_result.total_jobs or 0
    completed_jobs = int(stats_result.completed_jobs or 0)
    failed_jobs = int(stats_result.failed_jobs or 0)
    total_video_duration_minutes = (stats_result.total_duration_seconds or 0) / 60.0

    # Calculate account age in days
    account_age = datetime.utcnow() - current_user.created_at
    account_age_days = account_age.days

    return UserStatsResponse(
        user_id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        total_jobs=total_jobs,
        completed_jobs=completed_jobs,
        failed_jobs=failed_jobs,
        total_video_duration_minutes=round(total_video_duration_minutes, 2),
        account_age_days=account_age_days,
        created_at=current_user.created_at,
    )


@router.get("/history")
@limiter.limit("20/minute")
async def get_user_history(
    request: Request,
    page: int = 1,
    size: int = 10,
    search: str = "",
    sort: str = "desc",
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """
    Get current user's job history with pagination, search, and sorting.

    Args:
        request: FastAPI request object (required for rate limiting)
        page: Page number (default: 1)
        size: Items per page (default: 10, max: 50)
        search: Search term for video title (default: "")
        sort: Sort order - 'asc' or 'desc' (default: 'desc')
        current_user: Current authenticated user
        db: Database session

    Returns:
        Paginated list of user's jobs with metadata

    Raises:
        HTTPException: If validation fails
    """
    # Validate and limit page size
    page, size = validate_pagination(page, size, max_size=50)

    # Sanitize search query to prevent SQL injection in ILIKE
    safe_search = sanitize_search_query(search)

    # Validate sort order
    safe_sort = validate_sort_order(sort)

    # Build base query
    query = db.query(Job).filter(Job.user_id == current_user.id)

    # Apply search filter with sanitized query
    if safe_search:
        query = query.filter(Job.video_title.ilike(f"%{safe_search}%"))

    # Apply sorting
    if safe_sort == "asc":
        query = query.order_by(Job.created_at.asc())
    else:
        query = query.order_by(Job.created_at.desc())

    # Get total count for pagination
    total = query.count()

    # Calculate pagination
    offset = (page - 1) * size
    pages = (total + size - 1) // size  # Ceiling division

    # Get paginated results
    jobs = query.offset(offset).limit(size).all()

    # Format response
    items = [
        {
            "job_id": str(job.id),
            "video_title": job.video_title,
            "status": job.status.value,
            "progress": job.progress,
            "created_at": job.created_at.isoformat() if job.created_at else None,
            "completed_at": job.completed_at.isoformat() if job.completed_at else None,
            "video_duration": job.video_duration,
            "youtube_url": job.youtube_url,
        }
        for job in jobs
    ]

    return {
        "items": items,
        "total": total,
        "page": page,
        "size": size,
        "pages": pages,
    }


@router.get("/analytics", response_model=AnalyticsResponse)
@limiter.limit("10/minute")
async def get_user_analytics(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """
    Get user analytics data including quotas, trends, and activity.

    Args:
        request: FastAPI request object (required for rate limiting)
        current_user: Current authenticated user
        db: Database session

    Returns:
        Analytics data with quotas, trends, and distribution
    """
    from sqlalchemy import func
    from datetime import timedelta

    # 1. Calculate Quotas based on Tier
    is_pro = current_user.tier == "pro"

    # Credit System: 1 video processing = 40 credits
    # CREDITS_PER_VIDEO = 40
    from core.config import settings

    video_limit = settings.QUOTA_LIMIT_PRO if is_pro else settings.QUOTA_LIMIT_FREE
    # credit_limit = video_limit * CREDITS_PER_VIDEO  # Pro: 4000, Free: 200

    # Count jobs created in the current month
    today = datetime.utcnow()
    start_of_month = datetime(today.year, today.month, 1)

    # Count only successful jobs for usage (COMPLETED)
    # The requirement is "count the successful tutorials and deduct not the failed one"
    # However, the current implementation in `api/video.py` increments on creation.
    # To support "deduct not the failed one", we can either:
    # 1. Only count COMPLETED jobs here (but then pending jobs allow infinite spam?)
    # 2. Count ALL jobs here, but decrement on failure in video.py (Refund strategy)
    # The user accepted the "Refund Logic" plan, so we stick to counting ALL jobs here,
    # because `monthly_request_count` on the user model is what controls the quota.
    # Wait, `get_user_analytics` calculates usage on the fly from the jobs table?
    # Let's check lines 372-376.

    # It queries `func.count(Job.id)`.
    # If we implement refund logic by decrementing `monthly_request_count` on the User model,
    # we should probably rely on `monthly_request_count` here too for consistency,
    # OR continue querying the jobs table but exclude FAILED jobs if that's what the user wants?
    # User said: "it should count the successful totorials and deduct not the failed one"
    # User also approved "Refund Logic".
    # If I decrement `monthly_request_count` on failure, then `User.monthly_request_count` is the source of truth.
    # But this endpoint calculates `videos_used` from `Job` table count!
    # If I use `Job` table count, I must ensure I filter out failed jobs if I want them not to count.

    # Let's check `User.monthly_request_count` vs this query.
    # `deps_quota.py` uses `User.monthly_request_count`.
    # This endpoint seems to calculate it independently. This is INCONSISTENT.
    # I should use `current_user.monthly_request_count` to be consistent with the enforcement logic.

    videos_used = current_user.monthly_request_count

    # credits_used = videos_used * CREDITS_PER_VIDEO

    next_month = start_of_month.replace(
        month=start_of_month.month % 12 + 1,
        year=start_of_month.year + (start_of_month.month // 12),
    )
    reset_date = next_month.strftime("%Y-%m-%d")

    # 2. Usage Trends (Last 14 days)
    # Get daily job counts
    two_weeks_ago = today - timedelta(days=13)

    daily_counts = (
        db.query(
            func.date(Job.created_at).label("date"), func.count(Job.id).label("count")
        )
        .filter(Job.user_id == current_user.id, Job.created_at >= two_weeks_ago)
        .group_by(func.date(Job.created_at))
        .all()
    )

    # Fill in missing days
    trends_map = {str(d.date): d.count for d in daily_counts}
    usage_trends = []

    for i in range(14):
        d = two_weeks_ago + timedelta(days=i)
        date_str = d.strftime("%Y-%m-%d")
        usage_trends.append(
            {"date": d.strftime("%b %d"), "count": trends_map.get(date_str, 0)}
        )

    # 3. Activity Distribution (Mock/Simple since we don't have categories)
    # In a real app, this might come from video categories or tags
    activity_distribution = [
        {"name": "Education", "value": 45},
        {"name": "Gaming", "value": 25},
        {"name": "Tech", "value": 20},
        {"name": "Other", "value": 10},
    ]

    # Duration Quota (Monthly)
    duration_limit = 3000 if is_pro else 60  # Pro: 50 hours, Free: 1 hour

    total_duration_seconds = (
        db.query(func.sum(Job.video_duration))
        .filter(
            Job.user_id == current_user.id,
            Job.status == JobStatus.COMPLETED,
            Job.created_at >= start_of_month,
        )
        .scalar()
    ) or 0

    duration_used = round(total_duration_seconds / 60)
    duration_remaining = max(0, duration_limit - duration_used)

    # Determine if user is in "unlimited" mode (has custom API key)
    is_unlimited = UserService.is_user_unlimited(db, current_user.id)

    return {
        "is_unlimited": is_unlimited,
        "quotas": {
            "tutorials": {
                "total": video_limit,
                "used": videos_used,
                "remaining": video_limit - videos_used if not is_unlimited else 999999,
                "reset_date": reset_date,
                "is_unlimited": is_unlimited,
            },
            "duration_minutes": {
                "total": duration_limit,
                "used": duration_used,
                "remaining": duration_remaining if not is_unlimited else 999999,
                "reset_date": reset_date,
                "is_unlimited": is_unlimited,
            },
        },
        "usage_trends": usage_trends,
        "activity_distribution": activity_distribution,
    }


@router.get("/ai-settings", response_model=UserAISettingsResponse)
@limiter.limit("20/minute")
async def get_user_ai_settings(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """
    Get user's AI configuration.
    Returns masked API key for security.
    """
    settings = (
        db.query(UserAISettings)
        .filter(UserAISettings.user_id == current_user.id)
        .first()
    )

    if not settings:
        return UserAISettingsResponse(
            has_api_key=False,
            openai_base_url=None,
            gpt_model=None,
            whisper_model=None,
            ai_model_id=None,
            use_custom_key=False,
        )

    return UserAISettingsResponse(
        has_api_key=bool(settings.openai_api_key_encrypted),
        openai_api_key_masked="sk-or-••••••••"
        if settings.openai_api_key_encrypted
        else None,
        openai_base_url=settings.openai_base_url,
        gpt_model=settings.gpt_model,
        whisper_model=settings.whisper_model,
        ai_model_id=settings.ai_model_id,
        use_custom_key=settings.use_custom_key,
    )


@router.put("/ai-settings", response_model=UserAISettingsResponse)
@limiter.limit("5/minute")
async def update_user_ai_settings(
    request: Request,
    settings_update: UserAISettingsUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """
    Update user's AI configuration.
    Encrypts API key before storage.
    """
    user_settings = (
        db.query(UserAISettings)
        .filter(UserAISettings.user_id == current_user.id)
        .first()
    )

    if not user_settings:
        user_settings = UserAISettings(user_id=current_user.id)
        db.add(user_settings)

    encryption = EncryptionService()

    # Update fields if provided
    if settings_update.openai_api_key is not None:
        if settings_update.openai_api_key == "":
            user_settings.openai_api_key_encrypted = None
        else:
            # Defensively ignore masked keys if sent by client
            new_api_key_value = settings_update.openai_api_key
            if "•" not in new_api_key_value:
                user_settings.openai_api_key_encrypted = encryption.encrypt(
                    new_api_key_value
                )

    if settings_update.openai_base_url is not None:
        user_settings.openai_base_url = (
            settings_update.openai_base_url if settings_update.openai_base_url else None
        )

    if settings_update.gpt_model is not None:
        user_settings.gpt_model = (
            settings_update.gpt_model if settings_update.gpt_model else None
        )

    if settings_update.ai_model_id is not None:
        # Validate that the model exists if setting it
        if settings_update.ai_model_id:
            # Import here to avoid circular dependencies if any
            from models.ai_model import AIModel

            model_exists = (
                db.query(AIModel)
                .filter(AIModel.id == settings_update.ai_model_id)
                .first()
            )
            if not model_exists:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid AI Model ID: {settings_update.ai_model_id}",
                )
            user_settings.ai_model_id = settings_update.ai_model_id
        else:
            user_settings.ai_model_id = None

    if settings_update.whisper_model is not None:
        user_settings.whisper_model = (
            settings_update.whisper_model if settings_update.whisper_model else None
        )

    if settings_update.use_custom_key is not None:
        if settings_update.use_custom_key is True:
            # Check if we have a key (either new one or existing encrypted one)
            has_new_key = (
                settings_update.openai_api_key is not None
                and "•" not in settings_update.openai_api_key
                and settings_update.openai_api_key != ""
            )
            has_existing_key = user_settings.openai_api_key_encrypted is not None

            if not has_new_key and not has_existing_key:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Cannot enable custom AI provider without a valid API key.",
                )
            user_settings.use_custom_key = True
        else:
            user_settings.use_custom_key = False

    # Validate settings if they are being updated
    # Optimization: Only validate if a NEW key is provided or the Base URL is changed.
    # Toggling 'use_custom_key' alone should NOT trigger re-validation if we already have a key.
    is_new_key = (
        settings_update.openai_api_key is not None
        and settings_update.openai_api_key != ""
    )
    is_new_url = settings_update.openai_base_url is not None

    if user_settings.use_custom_key and (is_new_key or is_new_url):
        # Get the effective key and base URL for validation
        validation_key = settings_update.openai_api_key
        if validation_key is None and user_settings.openai_api_key_encrypted:
            try:
                validation_key = encryption.decrypt(
                    user_settings.openai_api_key_encrypted
                )
            except ValueError:
                # If stored key is corrupted, we can't validate.
                # Treat as if no key is present or force user to re-enter.
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Stored API key is invalid or corrupted. Please enter a new key.",
                )

        validation_url = settings_update.openai_base_url
        if validation_url is None:
            # check if using OpenRouter (auto-detect based on model_id OR the use_custom_key flag)
            if user_settings.ai_model_id or user_settings.use_custom_key:
                validation_url = "https://openrouter.ai/api/v1"
            else:
                validation_url = user_settings.openai_base_url

        if validation_key:
            try:
                AIService.validate_api_key(validation_key, validation_url)
            except Exception as e:
                # Provide specific feedback for authentication vs network/service issues
                error_msg = str(e).lower()
                if "401" in error_msg or "authentication" in error_msg:
                    detail = "Invalid API key. Verification failed."
                elif "timeout" in error_msg or "408" in error_msg:
                    detail = "Request timed out. Please try again later. (The AI provider may be busy)"
                else:
                    detail = f"AI verification failed: {str(e)}"

                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=detail,
                )

    try:
        db.commit()
        db.refresh(user_settings)
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update AI settings {str(e)}",
        )

    # Return updated settings (masked)
    return await get_user_ai_settings(request, current_user, db)


@router.delete("/ai-settings")
@limiter.limit("5/minute")
async def reset_user_ai_settings(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """
    Reset user's AI configuration to system defaults.
    """
    user_settings = (
        db.query(UserAISettings)
        .filter(UserAISettings.user_id == current_user.id)
        .first()
    )

    if user_settings:
        db.delete(user_settings)
        try:
            db.commit()
        except Exception:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to reset settings",
            )

    return {"message": "Settings reset to defaults"}
