"""
Token cleanup service for removing expired tokens from database
"""

from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from core.database import SessionLocal
from models.refresh_token import RefreshToken
from models.token_blacklist import TokenBlacklist
from models.email_verification import EmailVerificationToken
from models.password_reset import PasswordResetToken
import logging

logger = logging.getLogger(__name__)


def cleanup_expired_tokens(db: Session) -> dict:
    """
    Remove expired refresh tokens and blacklist entries from database.

    Args:
        db: Database session

    Returns:
        Dictionary with cleanup statistics
    """
    now = datetime.utcnow()

    # Count expired tokens before deletion
    expired_refresh_tokens = (
        db.query(RefreshToken).filter(RefreshToken.expires_at < now).count()
    )

    expired_blacklist_entries = (
        db.query(TokenBlacklist).filter(TokenBlacklist.expires_at < now).count()
    )

    expired_verification_tokens = (
        db.query(EmailVerificationToken)
        .filter(EmailVerificationToken.expires_at < now)
        .count()
    )

    expired_reset_tokens = (
        db.query(PasswordResetToken).filter(PasswordResetToken.expires_at < now).count()
    )

    # Delete expired refresh tokens
    db.query(RefreshToken).filter(RefreshToken.expires_at < now).delete()

    # Delete expired blacklist entries
    db.query(TokenBlacklist).filter(TokenBlacklist.expires_at < now).delete()

    # Delete expired verification tokens
    db.query(EmailVerificationToken).filter(
        EmailVerificationToken.expires_at < now
    ).delete()

    # Delete expired reset tokens
    db.query(PasswordResetToken).filter(PasswordResetToken.expires_at < now).delete()

    db.commit()

    stats = {
        "refresh_tokens_deleted": expired_refresh_tokens,
        "blacklist_entries_deleted": expired_blacklist_entries,
        "verification_tokens_deleted": expired_verification_tokens,
        "reset_tokens_deleted": expired_reset_tokens,
        "cleanup_time": now.isoformat(),
    }

    logger.info(f"Token cleanup completed: {stats}")
    return stats


def cleanup_revoked_tokens(db: Session, days_old: int = 30) -> int:
    """
    Remove old revoked refresh tokens from database.

    Args:
        db: Database session
        days_old: Remove revoked tokens older than this many days

    Returns:
        Number of tokens deleted
    """
    cutoff_date = datetime.utcnow() - timedelta(days=days_old)

    # Count revoked tokens before deletion
    count = (
        db.query(RefreshToken)
        .filter(RefreshToken.is_revoked, RefreshToken.created_at < cutoff_date)
        .count()
    )

    # Delete old revoked tokens
    db.query(RefreshToken).filter(
        RefreshToken.is_revoked, RefreshToken.created_at < cutoff_date
    ).delete()

    db.commit()

    logger.info(f"Removed {count} old revoked tokens (older than {days_old} days)")
    return count


def run_scheduled_cleanup():
    """
    Scheduled task to clean up expired tokens.
    This function is called by the scheduler.
    """
    db = SessionLocal()
    try:
        stats = cleanup_expired_tokens(db)
        revoked_count = cleanup_revoked_tokens(db, days_old=30)
        stats["old_revoked_tokens_deleted"] = revoked_count
        logger.info(f"Scheduled cleanup completed: {stats}")
    except Exception as e:
        logger.error(f"Error during scheduled cleanup: {e}")
        db.rollback()
    finally:
        db.close()
