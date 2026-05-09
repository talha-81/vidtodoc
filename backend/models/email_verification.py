"""
Email Verification Token model
"""

from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
from models.base import BaseModel


class EmailVerificationToken(BaseModel):
    """
    Model for storing email verification tokens.

    Relationships:
    - user: Many-to-one with User
    """

    __tablename__ = "email_verification_tokens"

    token = Column(String(255), unique=True, nullable=False, index=True)
    user_id = Column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    expires_at = Column(DateTime, nullable=False)
    is_used = Column(Boolean, default=False, nullable=False)

    # Relationships
    user = relationship("User", back_populates="email_verification_tokens")

    @property
    def is_expired(self) -> bool:
        """Check if the token has expired"""
        return datetime.utcnow() > self.expires_at

    @property
    def is_valid(self) -> bool:
        """Check if the token is valid (not used and not expired)"""
        return not self.is_used and not self.is_expired
