"""
Token Blacklist model for revoked tokens
"""

from sqlalchemy import Column, String, DateTime, Index
from models.base import BaseModel


class TokenBlacklist(BaseModel):
    """
    Token Blacklist model for storing revoked/blacklisted tokens.

    Used to invalidate tokens before their natural expiration (e.g., on logout).
    """

    __tablename__ = "token_blacklist"

    token_jti = Column(String(255), unique=True, nullable=False, index=True)
    blacklisted_at = Column(DateTime, nullable=False)
    expires_at = Column(DateTime, nullable=False)

    # Index for efficient cleanup queries
    __table_args__ = (Index("ix_token_blacklist_expires_at", "expires_at"),)

    def __repr__(self):
        return f"<TokenBlacklist(id={self.id}, jti={self.token_jti[:8]}..., blacklisted_at={self.blacklisted_at})>"
