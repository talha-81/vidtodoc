# UsageMetric model

from sqlalchemy import Column, String, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from models.base import BaseModel


class UsageMetric(BaseModel):
    """
    UsageMetric model for tracking user actions and analytics.

    Relationships:
    - user: Many-to-one with User (nullable for anonymous)
    - job: Many-to-one with Job (nullable)
    """

    __tablename__ = "usage_metrics"

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    job_id = Column(
        UUID(as_uuid=True), ForeignKey("jobs.id", ondelete="SET NULL"), nullable=True
    )
    action = Column(
        String(100), nullable=False, index=True
    )  # e.g., "video_processed", "pdf_downloaded"
    extra_data = Column(
        JSONB, nullable=True
    )  # Additional data (video duration, file size, etc.) - renamed from 'metadata' to avoid SQLAlchemy conflict
    ip_address = Column(String(45), nullable=True)  # IPv4 or IPv6
    user_agent = Column(String(500), nullable=True)

    # Relationships
    user = relationship("User", back_populates="usage_metrics")
    job = relationship("Job", back_populates="usage_metrics")

    # Index for time-series queries
    __table_args__ = (Index("ix_usage_metrics_created_at", "created_at"),)

    def __repr__(self):
        return (
            f"<UsageMetric(id={self.id}, action={self.action}, user_id={self.user_id})>"
        )
