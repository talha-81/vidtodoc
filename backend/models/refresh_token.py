"""
Refresh Token model for token rotation and management
"""

from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
from models.base import BaseModel


class RefreshToken(BaseModel):
    """
    Refresh Token model for storing and managing refresh tokens.

    Supports token rotation by tracking issued tokens and their revocation status.

    Relationships:
    - user: Many-to-one with User
    """

    __tablename__ = "refresh_tokens"

    token_jti = Column(String(255), unique=True, nullable=False, index=True)
    user_id = Column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    expires_at = Column(DateTime, nullable=False)
    is_revoked = Column(Boolean, default=False, nullable=False)

    # Relationships
    user = relationship("User", back_populates="refresh_tokens")

    # Composite indexes for optimized token queries
    __table_args__ = (
        # Index for cleaning up expired user tokens
        Index("ix_refresh_tokens_user_id_expires_at", "user_id", "expires_at"),
        # Index for finding active (non-revoked) user tokens
        Index("ix_refresh_tokens_user_id_is_revoked", "user_id", "is_revoked"),
        # Index for token expiration cleanup operations
        Index("ix_refresh_tokens_expires_at", "expires_at"),
    )

    def __repr__(self):
        return f"<RefreshToken(id={self.id}, user_id={self.user_id}, jti={self.token_jti[:8]}..., revoked={self.is_revoked})>"

    @property
    def is_expired(self) -> bool:
        """Check if the token has expired"""
        return datetime.utcnow() > self.expires_at

    @property
    def is_valid(self) -> bool:
        """Check if the token is valid (not revoked and not expired)"""
        return not self.is_revoked and not self.is_expired
