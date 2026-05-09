# User model

from sqlalchemy import Column, String, Boolean, Integer, DateTime
from datetime import datetime
from sqlalchemy.orm import relationship
from models.base import BaseModel


class User(BaseModel):
    """
    User model for authentication and user management.

    Relationships:
    - jobs: One-to-many with Job
    - usage_metrics: One-to-many with UsageMetric
    """

    __tablename__ = "users"

    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(
        String(100), unique=True, nullable=True, index=True
    )  # Nullable until set after verification
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_superuser = Column(Boolean, default=False, nullable=False)
    is_email_verified = Column(Boolean, default=False, nullable=False)
    email_verified_at = Column(DateTime, nullable=True)
    full_name = Column(String(255), nullable=True)

    # Onboarding fields
    onboarding_completed = Column(Boolean, default=False, nullable=False)
    primary_use_case = Column(
        String(100), nullable=True
    )  # Tutorial creation, Documentation, etc.
    video_types = Column(
        String(255), nullable=True
    )  # Comma-separated list of video types
    user_role = Column(
        String(100), nullable=True
    )  # Teacher, Developer, Content Creator, etc.

    # Quota & Rate Limiting fields
    tier = Column(String(20), default="free", nullable=False)  # "free" or "pro"
    referral_source = Column(String(255), nullable=True)
    monthly_request_count = Column(Integer, default=0, nullable=False)
    last_quota_reset_date = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    jobs = relationship("Job", back_populates="user", cascade="all, delete-orphan")
    usage_metrics = relationship(
        "UsageMetric", back_populates="user", cascade="all, delete-orphan"
    )
    refresh_tokens = relationship(
        "RefreshToken", back_populates="user", cascade="all, delete-orphan"
    )
    email_verification_tokens = relationship(
        "EmailVerificationToken", back_populates="user", cascade="all, delete-orphan"
    )
    password_reset_tokens = relationship(
        "PasswordResetToken", back_populates="user", cascade="all, delete-orphan"
    )
    ai_settings = relationship(
        "UserAISettings",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )

    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, username={self.username})>"
