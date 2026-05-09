from uuid import UUID
from sqlalchemy.orm import Session
from models.user_ai_settings import UserAISettings


class UserService:
    """
    Service for handling user-related logic and permissions.
    """

    @staticmethod
    def is_user_unlimited(db: Session, user_id: UUID) -> bool:
        """
        Check if user has unlimited AI access (via custom API key).
        """
        user_settings = (
            db.query(UserAISettings).filter(UserAISettings.user_id == user_id).first()
        )
        return user_settings is not None and user_settings.use_custom_key
