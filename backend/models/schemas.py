# Pydantic models for request/response validation
from typing import List, Optional, Dict, Any
from uuid import UUID  # noqa: F401
from datetime import datetime
from pydantic import BaseModel, HttpUrl, Field, EmailStr  # noqa: F401


class VideoRequest(BaseModel):
    """Request model for video processing"""

    youtube_url: str = Field(..., description="YouTube video URL to process")


class JobResponse(BaseModel):
    """Response when job is created"""

    job_id: str = Field(..., description="Unique job identifier")
    message: str = Field(default="Processing started", description="Status message")


class JobResponse(BaseModel):  # noqa: F811
    """Response when job is created"""

    job_id: str = Field(..., description="Unique job identifier")
    message: str = Field(default="Processing started", description="Status message")


class ProcessingStatus(BaseModel):
    """Processing status response"""

    status: str = Field(
        ..., description="Current status: downloading, transcribing, completed, error"
    )
    progress: int = Field(..., ge=0, le=100, description="Progress percentage")
    message: Optional[str] = Field(None, description="Error message if status is error")


class StatusResponse(BaseModel):
    """Detailed status response for a job"""

    job_id: str = Field(..., description="Job identifier")
    status: str = Field(..., description="Current job status")
    progress: int = Field(..., ge=0, le=100, description="Progress percentage")
    message: Optional[str] = Field(None, description="Status or error message")
    created_at: Optional[datetime] = Field(None, description="Job creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")


class TutorialStepResponse(BaseModel):
    """Single tutorial step response"""

    step_number: int = Field(..., description="Step sequence number")
    title: str = Field(..., description="Step title")
    explanation: str = Field(..., description="Detailed explanation")
    frame: Optional[str] = Field(None, description="Associated image filename")
    timestamp: Optional[float] = Field(None, description="Video timestamp in seconds")

    class Config:
        from_attributes = True  # Allows creation from ORM models


class TutorialResponse(BaseModel):
    """Complete tutorial response"""

    id: int = Field(..., description="Tutorial database ID")
    job_id: str = Field(..., description="Associated job ID")
    title: str = Field(..., description="Tutorial title")
    introduction: str = Field(..., description="Tutorial introduction")
    steps: List[TutorialStepResponse] = Field(
        default_factory=list, description="List of tutorial steps"
    )
    created_at: Optional[datetime] = Field(None, description="Creation timestamp")

    class Config:
        from_attributes = True


class StatusResponse(BaseModel):  # noqa: F811
    """Detailed status response for a job"""

    job_id: str = Field(..., description="Job identifier")
    status: str = Field(..., description="Current job status")
    progress: int = Field(..., ge=0, le=100, description="Progress percentage")
    message: Optional[str] = Field(None, description="Status or error message")
    created_at: Optional[datetime] = Field(None, description="Job creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")


class TutorialStepResponse(BaseModel):
    """Single tutorial step response"""

    step_number: int = Field(..., description="Step sequence number")
    title: str = Field(..., description="Step title")
    explanation: str = Field(..., description="Detailed explanation")
    frame: Optional[str] = Field(None, description="Associated image filename")
    timestamp: Optional[float] = Field(None, description="Video timestamp in seconds")

    class Config:
        from_attributes = True  # Allows creation from ORM models


class TutorialResponse(BaseModel):  # noqa: F811
    """Complete tutorial response"""

    id: int = Field(..., description="Tutorial database ID")
    job_id: str = Field(..., description="Associated job ID")
    title: str = Field(..., description="Tutorial title")
    introduction: str = Field(..., description="Tutorial introduction")
    steps: List[TutorialStepResponse] = Field(
        default_factory=list, description="List of tutorial steps"
    )
    created_at: Optional[datetime] = Field(None, description="Creation timestamp")

    class Config:
        from_attributes = True


class TutorialStep(BaseModel):
    """Single tutorial step (legacy, for compatibility)"""

    """Single tutorial step (legacy, for compatibility)"""

    step_number: int
    title: str
    explanation: str
    frame: Optional[str] = None
    timestamp: Optional[float] = None


class TutorialData(BaseModel):
    """Complete tutorial structure (legacy, for compatibility)"""

    """Complete tutorial structure (legacy, for compatibility)"""

    title: str
    introduction: str
    steps: List[TutorialStep]


class FrameData(BaseModel):
    """Frame metadata"""

    timestamp: float = Field(..., description="Timestamp in video (seconds)")
    path: str = Field(..., description="File path to frame image")
    base64: str = Field(..., description="Base64 encoded image data")
    timestamp: float = Field(..., description="Timestamp in video (seconds)")
    path: str = Field(..., description="File path to frame image")
    base64: str = Field(..., description="Base64 encoded image data")


class CompletedStatus(ProcessingStatus):
    """Extended status for completed jobs"""

    html_path: Optional[str] = Field(None, description="Path to generated HTML")
    tutorial_data: Optional[Dict[str, Any]] = Field(
        None, description="Tutorial data structure"
    )
    job_dir: Optional[str] = Field(None, description="Job directory path")


class ErrorResponse(BaseModel):
    """Standard error response"""

    detail: str = Field(..., description="Error message")
    error_type: str = Field(..., description="Type of error")
    job_id: Optional[str] = Field(None, description="Related job ID if applicable")


class ErrorLog(BaseModel):
    """Schema for error logs"""

    timestamp: str = Field(..., description="Error timestamp")
    level: str = Field(..., description="Log level")
    message: str = Field(..., description="Error message")
    logger_name: Optional[str] = Field(None, description="Logger name")


class HealthResponse(BaseModel):
    """Health check response"""

    status: str = Field(..., description="Service health status")
    timestamp: Optional[datetime] = Field(
        default_factory=datetime.utcnow, description="Check timestamp"
    )


# Authentication Schemas


class UserCreate(BaseModel):
    """Schema for user registration"""

    email: str = Field(..., description="User email address")
    username: Optional[str] = Field(
        None,
        min_length=3,
        max_length=100,
        description="Username (optional, auto-generated if missing)",
    )
    password: str = Field(..., min_length=8, description="User password")
    tier: Optional[str] = Field(default="free", description="User tier (free/pro)")


class UserLogin(BaseModel):
    """Schema for user login"""

    username: str = Field(..., description="Username or email")
    password: str = Field(..., description="User password")


class UserResponse(BaseModel):
    """Schema for user data in responses"""

    id: UUID = Field(..., description="User ID (UUID)")
    email: str = Field(..., description="User email")
    username: Optional[str] = Field(
        None, description="Username (set after verification)"
    )
    is_active: bool = Field(..., description="Whether user is active")
    is_superuser: bool = Field(..., description="Whether user is superuser")
    created_at: Optional[datetime] = Field(
        None, description="Account creation timestamp"
    )
    tier: Optional[str] = Field("free", description="User subscription tier")
    role: Optional[str] = Field(
        None, description="User role (student, professional, etc.)"
    )
    referral_source: Optional[str] = Field(None, description="How user heard about us")
    onboarding_completed: bool = Field(
        False, description="Whether user completed onboarding"
    )
    full_name: Optional[str] = Field(None, description="User's full name")
    is_unlimited: bool = Field(
        False, description="Whether user has unlimited access via custom API key"
    )

    class Config:
        from_attributes = True


class Token(BaseModel):
    """JWT token response"""

    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")


class TokenResponse(BaseModel):
    """JWT token response with refresh token and onboarding status"""

    access_token: str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type")
    needs_username: bool = Field(
        False, description="Whether user needs to set username"
    )
    needs_onboarding: bool = Field(
        False, description="Whether user needs to complete onboarding"
    )
    user: Optional[UserResponse] = Field(None, description="User profile data")


class RefreshTokenRequest(BaseModel):
    """Request to refresh access token"""

    refresh_token: str = Field(..., description="Refresh token")


class VerificationRequest(BaseModel):
    """Schema for email verification request"""

    token: str = Field(..., description="Verification token")


class EmailRequest(BaseModel):
    """Schema for requesting email action (accepts email OR username for convenience)"""

    email: str = Field(..., description="User email address or username")


class PasswordResetConfirm(BaseModel):
    """Schema for resetting password"""

    token: str = Field(..., description="Reset token")
    new_password: str = Field(..., min_length=8, description="New password")


class SetUsernameRequest(BaseModel):
    """Schema for setting username after email verification"""

    username: str = Field(
        ..., min_length=3, max_length=100, description="Desired username"
    )


class OnboardingRequest(BaseModel):
    """Schema for completing onboarding questionnaire"""

    primary_use_case: str = Field(
        ..., description="Primary use case (Tutorial Creation, Documentation, etc.)"
    )
    video_types: str = Field(..., description="Comma-separated video types")
    user_role: str = Field(
        ..., description="Professional role (Teacher, Developer, etc.)"
    )


class VerifyEmailResponse(BaseModel):
    """Response after successful email verification"""

    message: str = Field(..., description="Success message")
    access_token: Optional[str] = Field(
        None, description="Temporary access token for onboarding"
    )
    needs_username: bool = Field(..., description="Whether user needs to set username")
    needs_onboarding: bool = Field(
        ..., description="Whether user needs to complete onboarding"
    )


class TokenData(BaseModel):
    """Data extracted from JWT token"""

    username: Optional[str] = None


# User Management Schemas


class UserProfileUpdate(BaseModel):
    """Schema for updating user profile"""

    email: Optional[str] = Field(None, description="Updated email address")
    username: Optional[str] = Field(
        None, min_length=3, max_length=100, description="Updated username"
    )
    full_name: Optional[str] = Field(None, description="Updated full name")
    role: Optional[str] = Field(None, description="User role")
    referral_source: Optional[str] = Field(None, description="Referral source")

    class Config:
        from_attributes = True


class TierUpdate(BaseModel):
    """Schema for updating user tier"""

    tier: str = Field(..., description="New tier (free/pro)")


class UserStatsResponse(BaseModel):
    """Schema for user statistics"""

    user_id: UUID = Field(..., description="User ID")
    username: str = Field(..., description="Username")
    email: str = Field(..., description="User email")
    total_jobs: int = Field(..., description="Total number of jobs created")
    completed_jobs: int = Field(..., description="Number of completed jobs")
    failed_jobs: int = Field(..., description="Number of failed jobs")
    total_video_duration_minutes: float = Field(
        ..., description="Total video duration processed in minutes"
    )
    account_age_days: int = Field(..., description="Days since account creation")
    created_at: datetime = Field(..., description="Account creation timestamp")

    class Config:
        from_attributes = True


# Analytics Schemas


class QuotaInfo(BaseModel):
    """Schema for resource quota information"""

    total: int
    used: int
    remaining: int
    reset_date: str


class UserQuotas(BaseModel):
    """Schema for user resource quotas"""

    tutorials: QuotaInfo
    duration_minutes: QuotaInfo


class UsageTrend(BaseModel):
    """Schema for daily usage trend"""

    date: str
    count: int


class ActivityDistribution(BaseModel):
    """Schema for activity category distribution"""

    name: str
    value: int


class AnalyticsResponse(BaseModel):
    """Schema for user analytics data"""

    quotas: UserQuotas
    usage_trends: List[UsageTrend]
    activity_distribution: List[ActivityDistribution]


class UserAISettingsUpdate(BaseModel):
    """Schema for updating user AI settings"""

    openai_api_key: Optional[str] = Field(None, description="OpenRouter API Key")
    openai_base_url: Optional[str] = Field(
        None, description="Custom Base URL (optional)"
    )
    ai_model_id: Optional[str] = Field(None, description="Selected AI Model ID")
    use_custom_key: Optional[bool] = Field(
        None, description="Whether to use the custom key"
    )

    # Legacy fields support
    gpt_model: Optional[str] = Field(None, description="Legacy GPT Model override")
    whisper_model: Optional[str] = Field(
        None, description="Legacy Whisper Model override"
    )


class UserAISettingsResponse(BaseModel):
    """Schema for user AI settings response"""

    openai_base_url: Optional[str] = None
    gpt_model: Optional[str] = None
    whisper_model: Optional[str] = None
    ai_model_id: Optional[str] = None
    has_api_key: bool = Field(..., description="Whether a custom key is set")
    openai_api_key_masked: Optional[str] = Field(
        None, description="Masked API Key for display"
    )
    use_custom_key: bool = Field(False, description="Whether the custom key is active")

    class Config:
        from_attributes = True


class UserAdminUpdate(BaseModel):
    """Schema for updating user validation by admin"""

    is_active: Optional[bool] = Field(None, description="Set active status")
    is_superuser: Optional[bool] = Field(None, description="Set superuser status")
    tier: Optional[str] = Field(None, description="Set user tier (free/pro)")


class UserList(BaseModel):
    """Schema for listing users"""

    users: List[UserResponse]
    total: int
    page: int
    size: int
    pages: int


class QueueStatus(BaseModel):
    """Schema for queue status metrics"""

    pending: int = Field(..., description="Jobs pending")
    processing: int = Field(..., description="Jobs processing")
    completed: int = Field(..., description="Jobs completed")
    failed: int = Field(..., description="Jobs failed")
    total_active: int = Field(..., description="Total active jobs")


class SystemMetrics(BaseModel):
    """Schema for system-wide metrics"""

    total_users: int
    active_users: int
    daily_active_users: int
    total_jobs: int
    total_videos_processed: int
    total_duration_minutes: float
    total_errors: int
    queue_status: QueueStatus
