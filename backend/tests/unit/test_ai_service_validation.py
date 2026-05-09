import pytest
from unittest.mock import MagicMock, patch
from services.ai_service import AIService


def test_validate_api_key_openai_success():
    """Test successful validation with OpenAI (default URL)"""
    with patch("services.ai_service.OpenAI") as MockOpenAI:
        # Setup mock client
        mock_client = MagicMock()
        MockOpenAI.return_value = mock_client

        # Mock successful model list
        mock_client.models.list.return_value = ["gpt-4"]

        # Should not raise exception
        AIService.validate_api_key("sk-test-key")

        # Verify client init
        MockOpenAI.assert_called_with(api_key="sk-test-key", base_url=None)


def test_validate_api_key_openrouter_success():
    """Test successful validation with OpenRouter (custom URL)"""
    with patch("services.ai_service.OpenAI") as MockOpenAI:
        mock_client = MagicMock()
        MockOpenAI.return_value = mock_client

        base_url = "https://openrouter.ai/api/v1"
        AIService.validate_api_key("sk-or-test-key", base_url)

        MockOpenAI.assert_called_with(api_key="sk-or-test-key", base_url=base_url)


def test_validate_api_key_failure():
    """Test validation failure propagates exception"""
    with patch("services.ai_service.OpenAI") as MockOpenAI:
        mock_client = MagicMock()
        MockOpenAI.return_value = mock_client

        # Mock exception
        mock_client.models.list.side_effect = Exception("Invalid API Key")

        with pytest.raises(Exception) as exc:
            AIService.validate_api_key("bad-key")

        assert "Invalid API Key" in str(exc.value)
