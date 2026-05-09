# Job model

from sqlalchemy import (
    Column,
    String,
    Integer,
    Text,
    DateTime,
    Enum as SQLEnum,
    ForeignKey,
    Index,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from models.base import BaseModel
import enum


class JobStatus(str, enum.Enum):
    """Job status enumeration"""

    PENDING = "pending"
    DOWNLOADING = "downloading"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Job(BaseModel):
    """
    Job model for tracking video processing jobs.

    Relationships:
    - user: Many-to-one with User (nullable for anonymous)
    - tutorial: One-to-one with Tutorial
    - usage_metrics: One-to-many with UsageMetric
    """

    __tablename__ = "jobs"

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    youtube_url = Column(String(500), nullable=False)
    status = Column(
        SQLEnum(JobStatus), default=JobStatus.PENDING, nullable=False, index=True
    )
    progress = Column(Integer, default=0, nullable=False)  # 0-100
    message = Column(String(500), nullable=True)
    error_message = Column(Text, nullable=True)
    video_title = Column(String(500), nullable=True)
    video_duration = Column(Integer, nullable=True)  # Duration in seconds
    completed_at = Column(DateTime, nullable=True)

    # Relationships
    user = relationship("User", back_populates="jobs")
    tutorial = relationship(
        "Tutorial", back_populates="job", uselist=False, cascade="all, delete-orphan"
    )
    usage_metrics = relationship(
        "UsageMetric", back_populates="job", cascade="all, delete-orphan"
    )

    # Composite indexes for optimized queries
    __table_args__ = (
        # Index for filtering user jobs by status (e.g., user stats queries)
        Index("ix_jobs_user_id_status", "user_id", "status"),
        # Index for ordering user jobs by creation date
        Index("ix_jobs_user_id_created_at", "user_id", "created_at"),
        # Index for cleanup operations and date-based queries
        Index("ix_jobs_created_at", "created_at"),
        # Index for reporting and completed job queries
        Index("ix_jobs_completed_at", "completed_at"),
    )

    def __repr__(self):
        return f"<Job(id={self.id}, status={self.status}, youtube_url={self.youtube_url[:50]})>"
