import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from unittest.mock import patch
from main import app
from core.database import Base
from api.deps import get_db
from models.user import User
from models.user_ai_settings import UserAISettings
from models.ai_model import AIModel
from core.encryption import EncryptionService
import os

# Use environment variable for test database URL
SQLALCHEMY_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL", "postgresql://postgres:zoro@localhost:5432/vid2doc_test"
)

# Create test engine
engine = create_engine(SQLALCHEMY_DATABASE_URL, echo=False)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(scope="function", autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)

    # Seed ai_models
    db = TestingSessionLocal()
    if db.query(AIModel).count() == 0:
        models = [
            AIModel(
                id="gpt-4o-mini",
                name="GPT-4o Mini",
                provider="openai",
                is_active=True,
                is_system_model=True,
            ),
            AIModel(
                id="gpt-5.1",
                name="GPT-5.1",
                provider="openai",
                is_active=True,
                is_system_model=True,
            ),
            AIModel(
                id="gpt-5.2",
                name="GPT-5.2",
                provider="openai",
                is_active=True,
                is_system_model=True,
            ),
            AIModel(
                id="anthropic/claude-4.5-sonnet",
                name="Claude Sonnet 4.5",
                provider="anthropic",
                is_active=True,
                is_system_model=False,
            ),
            AIModel(
                id="google/gemini-3-pro-preview",
                name="Gemini 3 Pro Preview",
                provider="google",
                is_active=True,
                is_system_model=False,
            ),
        ]
        db.add_all(models)
        db.commit()
    db.close()

    yield
    Base.metadata.drop_all(bind=engine)


def create_test_user(
    username="testuser", email="test@example.com", password="password"
):
    client.post(
        "/api/auth/register",
        json={"username": username, "email": email, "password": password},
    )
    response = client.post(
        "/api/auth/login", data={"username": username, "password": password}
    )
    return response.json()["access_token"]


class TestUserAISettings:
    @patch("services.ai_service.AIService.validate_api_key")
    def test_get_models_filtering(self, mock_validate):
        mock_validate.return_value = True
        token = create_test_user(username="filter_user", email="filter@example.com")

        # 1. Default User -> System Models
        response = client.get(
            "/api/ai/models", headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        models = response.json()
        assert len(models) > 0
        for m in models:
            assert m["id"] in ["gpt-4o-mini", "gpt-5.1", "gpt-5.2"]

        # 2. Add Custom Key -> OpenRouter Models
        client.put(
            "/api/user/ai-settings",
            headers={"Authorization": f"Bearer {token}"},
            json={"openai_api_key": "sk-test-key", "use_custom_key": True},
        )

        response = client.get(
            "/api/ai/models", headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        models = response.json()
        assert len(models) > 0
        for m in models:
            assert "/" in m["id"]  # OpenRouter convention
            assert m["id"] not in ["gpt-4o-mini", "gpt-5.1", "gpt-5.2"]

    def test_get_settings_empty(self):
        token = create_test_user()
        response = client.get(
            "/api/user/ai-settings", headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()

        # Updated assertions for new schema
        assert data["has_api_key"] is False
        assert data["ai_model_id"] is None
        assert data["openai_base_url"] is None
        assert data["gpt_model"] is None

    @patch("services.ai_service.AIService.validate_api_key")
    def test_update_settings(self, mock_validate):
        # Mock validation to pass
        mock_validate.return_value = True

        token = create_test_user()
        payload = {
            "openai_api_key": "sk-test-key-123",
            "openai_base_url": "https://openrouter.ai/api/v1",
            "ai_model_id": "anthropic/claude-4.5-sonnet",
            "whisper_model": "large",
            "use_custom_key": True,
        }

        response = client.put(
            "/api/user/ai-settings",
            headers={"Authorization": f"Bearer {token}"},
            json=payload,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["has_api_key"] is True
        assert data["ai_model_id"] == "anthropic/claude-4.5-sonnet"
        assert data["whisper_model"] == "large"

    def test_update_partial_settings_no_key(self):
        token = create_test_user()

        # Update only model (no validation triggered if key not touched)
        response = client.put(
            "/api/user/ai-settings",
            headers={"Authorization": f"Bearer {token}"},
            json={"whisper_model": "large"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["whisper_model"] == "large"
        assert data["has_api_key"] is False

    def test_delete_settings(self):
        token = create_test_user()
        # Create settings first
        client.put(
            "/api/user/ai-settings",
            headers={"Authorization": f"Bearer {token}"},
            json={"whisper_model": "medium"},
        )

        response = client.delete(
            "/api/user/ai-settings", headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        assert response.json()["message"] == "Settings reset to defaults"

        # Verify reset
        get_response = client.get(
            "/api/user/ai-settings", headers={"Authorization": f"Bearer {token}"}
        )
        assert get_response.json()["has_api_key"] is False
        assert get_response.json()["whisper_model"] is None

    @patch("services.ai_service.AIService.validate_api_key")
    def test_quota_bypass_logic(self, mock_validate):
        # Mock validation to pass for custom key
        mock_validate.return_value = True

        # 1. User without custom key -> Quota should increase
        token1 = create_test_user(username="user1", email="user1@com")

        # Use patch for video.py import too if needed, but we patched the class method globally?
        # `patch("services.ai_service.AIService.validate_api_key")` patches where it's defined.
        # This usually works if modules import the class `from services.ai_service import AIService`.

        client.post(
            "/api/video/process",
            headers={"Authorization": f"Bearer {token1}"},
            json={"youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"},
        )

        db = TestingSessionLocal()
        user1 = db.query(User).filter(User.username == "user1").first()
        assert user1.monthly_request_count == 1
        db.close()

        # 2. User WITH custom key -> Quota should NOT increase
        # Create user and manually inject settings to be sure
        token2 = create_test_user(username="user2", email="user2@com")

        db = TestingSessionLocal()
        user2_obj = db.query(User).filter(User.username == "user2").first()

        settings = UserAISettings(
            user_id=user2_obj.id,
            openai_api_key_encrypted=EncryptionService().encrypt("sk-fake-key"),
            openai_base_url="https://openrouter.ai/api/v1",
            ai_model_id="anthropic/claude-3-sonnet",
            use_custom_key=True,
        )
        db.add(settings)
        db.commit()
        db.close()

        # Trigger process
        client.post(
            "/api/video/process",
            headers={"Authorization": f"Bearer {token2}"},
            json={"youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"},
        )

        db = TestingSessionLocal()
        user2 = db.query(User).filter(User.username == "user2").first()
        # Should remain 0 because custom key was used
        assert user2.monthly_request_count == 0
        db.close()
