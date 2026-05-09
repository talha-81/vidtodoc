from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime

from core.database import get_db
from models.user import User
from api.deps import get_current_active_user

from core.config import settings
from utils.logger import logger


# Quota constants
# Using settings for limits to allow easy adjustment
def get_tier_limit(tier: str) -> int:
    if tier == "pro":
        return settings.QUOTA_LIMIT_PRO
    return settings.QUOTA_LIMIT_FREE


QUOTA_RESET_DAYS = 30


async def check_quota(
    current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)
) -> User:
    """
    Check if user has sufficient quota and handle monthly reset.
    Returns user if quota is available, raises 429 otherwise.
    NOTE: This does NOT increment the quota. That happens in the endpoint.
    """

    # 1. Check for Monthly Reset (Lazy Reset)
    now = datetime.utcnow()
    if current_user.last_quota_reset_date:
        days_since_reset = (now - current_user.last_quota_reset_date).days
        if days_since_reset >= QUOTA_RESET_DAYS:
            # Reset quota
            current_user.monthly_request_count = 0
            current_user.last_quota_reset_date = now
            db.commit()
            db.refresh(current_user)

    # 2. Check Quota Limit
    user_tier = current_user.tier.lower() if current_user.tier else "free"
    limit = get_tier_limit(user_tier)

    if current_user.monthly_request_count >= limit:
        # Check if user has custom AI settings to bypass quota
        from models.user_ai_settings import UserAISettings

        user_settings = (
            db.query(UserAISettings)
            .filter(UserAISettings.user_id == current_user.id)
            .first()
        )
        has_custom_key = user_settings and user_settings.use_custom_key

        if not has_custom_key:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Monthly quota exceeded for {user_tier} tier. Limit: {limit}",
            )
        else:
            logger.info(
                f"User {current_user.id} has reached limit but using custom API key - Allowing bypass"
            )

    return current_user
