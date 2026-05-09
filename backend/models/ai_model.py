from sqlalchemy import Column, String, Integer, Boolean, Text
from models.base import BaseModel


class AIModel(BaseModel):
    """
    AI Model definition stored in database.
    Allows dynamic management of available models without code changes.
    """

    __tablename__ = "ai_models"

    id = Column(String(100), primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    context_length = Column(Integer, nullable=False, default=4096)
    provider = Column(
        String(50), nullable=False
    )  # e.g. "openai", "anthropic", "google"
    is_active = Column(Boolean, default=True, nullable=False)
    is_vision_capable = Column(Boolean, default=False, nullable=False)
    is_system_model = Column(Boolean, default=False, nullable=False)
