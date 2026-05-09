from fastapi import APIRouter, Depends
from typing import List
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy.sql.expression import true
from core.database import get_db
from models.ai_model import AIModel as DbAIModel
from api.deps import get_current_user
from models.user import User

router = APIRouter()


class AIModel(BaseModel):
    id: str
    name: str
    description: str | None = None
    context_length: int | None = None
    provider: str
    is_vision_capable: bool = False


@router.get("/models", response_model=List[AIModel])
async def get_models(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    provider: str | None = None,
):
    """
    Fetch accessible models from database based on user settings or explicit provider.
    - provider="openai" -> System Models
    - provider="openrouter" -> OpenRouter Models
    - No provider -> Auto-detect based on key presence
    """
    show_system_models = True

    if provider:
        if provider == "openai":
            show_system_models = True
        elif provider == "openrouter":
            show_system_models = False
    else:
        # Fallback to existing logic
        if (
            current_user.ai_settings
            and current_user.ai_settings.openai_api_key_encrypted
        ):
            show_system_models = False

    models = (
        db.query(DbAIModel)
        .filter(
            DbAIModel.is_active == true(),
            DbAIModel.is_system_model == show_system_models,
        )
        .all()
    )

    return [
        AIModel(
            id=m.id,
            name=m.name,
            description=m.description,
            context_length=m.context_length,
            provider=m.provider,
            is_vision_capable=m.is_vision_capable,
        )
        for m in models
    ]
