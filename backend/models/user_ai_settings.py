from sqlalchemy import Column, String, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from models.base import BaseModel


class UserAISettings(BaseModel):
    """
    User-specific AI configuration settings.
    Stores encrypted API keys and preference overrides.
    """

    __tablename__ = "user_ai_settings"

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    openai_api_key_encrypted = Column(String(512), nullable=True)  # Store encrypted key
    openai_base_url = Column(String(512), nullable=True)  # Override base URL
    gpt_model = Column(String(100), nullable=True)  # Override GPT model
    whisper_model = Column(String(100), nullable=True)  # Override Whisper model
    use_custom_key = Column(
        Boolean, default=False, nullable=False
    )  # Whether to use the custom key

    # Link to selected AI Model (if using custom key)
    ai_model_id = Column(String(100), ForeignKey("ai_models.id"), nullable=True)

    # Relationships
    user = relationship("User", back_populates="ai_settings")
    selected_model = relationship("AIModel")
