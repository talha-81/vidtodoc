"""
Tests for ai_service.py
"""

from unittest.mock import patch, MagicMock
import pytest

from services.ai_service import AIService


class TestAIService:
    """Test suite for AIService"""

    def test_structure_tutorial_happy_path(self, mock_openai_client, sample_transcript):
        """Test successful tutorial structuring"""
        with patch("services.ai_service.OpenAI", return_value=mock_openai_client):
            service = AIService()
            result = service.structure_tutorial(sample_transcript)

            assert result["title"] == "Test Tutorial"
            assert result["introduction"] == "Test intro"
            assert len(result["steps"]) == 1
            assert result["steps"][0]["step_number"] == 1
            assert mock_openai_client.chat.completions.create.called

    def test_structure_tutorial_caching(self, mock_openai_client, sample_transcript):
        """Test that caching prevents redundant API calls"""
        with patch("services.ai_service.OpenAI", return_value=mock_openai_client):
            service = AIService()

            # First call
            result1 = service.structure_tutorial(sample_transcript)
            call_count_1 = mock_openai_client.chat.completions.create.call_count

            # Second call with same transcript
            result2 = service.structure_tutorial(sample_transcript)
            call_count_2 = mock_openai_client.chat.completions.create.call_count

            # Should use cache, no additional API call
            assert call_count_1 == call_count_2
            assert result1 == result2

    def test_structure_tutorial_api_error(self, sample_transcript):
        """Test that API errors are raised (no silent fallback)"""
        mock_client = MagicMock()
        mock_client.chat.completions.create.side_effect = Exception("API Error")

        with patch("services.ai_service.OpenAI", return_value=mock_client):
            service = AIService()
            # Service should now re-raise the exception
            with pytest.raises(Exception, match="API Error"):
                service.structure_tutorial(sample_transcript)

    def test_structure_tutorial_empty_transcript(self, mock_openai_client):
        """Test handling of empty transcript"""
        with patch("services.ai_service.OpenAI", return_value=mock_openai_client):
            service = AIService()
            result = service.structure_tutorial("")

            # Should still work (API will handle it or fallback)
            assert "title" in result
            assert "steps" in result

    def test_select_best_frame_single_frame(self, mock_openai_client):
        """Test frame selection with only one frame"""
        with patch("services.ai_service.OpenAI", return_value=mock_openai_client):
            service = AIService()
            step = {"step_number": 1, "title": "Test", "explanation": "Test"}
            frames = [{"base64": "fake1", "timestamp": 1.0}]

            result = service.select_best_frame(step, frames)

            # Should return the only frame without API call
            assert result == frames[0]

    def test_select_best_frame_happy_path(self, mock_openai_client):
        """Test successful frame selection"""
        # Mock response to return "1"
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "1"
        mock_response.usage.total_tokens = 100
        mock_response.usage.prompt_tokens = 80
        mock_response.usage.completion_tokens = 20
        mock_openai_client.chat.completions.create.return_value = mock_response

        with patch("services.ai_service.OpenAI", return_value=mock_openai_client):
            service = AIService()
            step = {
                "step_number": 1,
                "title": "Test",
                "explanation": "Test explanation",
            }
            frames = [
                {"base64": "fake1", "timestamp": 1.0},
                {"base64": "fake2", "timestamp": 2.0},
            ]

            result = service.select_best_frame(step, frames)

            assert result == frames[0]
            assert mock_openai_client.chat.completions.create.called

    def test_select_best_frame_caching(self, mock_openai_client):
        """Test frame selection caching"""
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "2"
        mock_response.usage.total_tokens = 100
        mock_response.usage.prompt_tokens = 80
        mock_response.usage.completion_tokens = 20
        mock_openai_client.chat.completions.create.return_value = mock_response

        with patch("services.ai_service.OpenAI", return_value=mock_openai_client):
            service = AIService()
            step = {"step_number": 1, "title": "Test", "explanation": "Test"}
            frames = [
                {"base64": "fake1", "timestamp": 1.0},
                {"base64": "fake2", "timestamp": 2.0},
            ]

            # First call
            result1 = service.select_best_frame(step, frames)
            call_count_1 = mock_openai_client.chat.completions.create.call_count

            # Second call with same step
            result2 = service.select_best_frame(step, frames)
            call_count_2 = mock_openai_client.chat.completions.create.call_count

            # Should use cache
            assert call_count_1 == call_count_2
            assert result1 == result2

    def test_select_best_frame_api_error(self):
        """Test fallback when frame selection API fails"""
        mock_client = MagicMock()
        mock_client.chat.completions.create.side_effect = Exception("API Error")

        with patch("services.ai_service.OpenAI", return_value=mock_client):
            service = AIService()
            step = {"step_number": 1, "title": "Test", "explanation": "Test"}
            frames = [
                {"base64": "fake1", "timestamp": 1.0},
                {"base64": "fake2", "timestamp": 2.0},
                {"base64": "fake3", "timestamp": 3.0},
            ]

            result = service.select_best_frame(step, frames)

            # Should return middle frame as fallback
            assert result == frames[1]

    def test_select_best_frame_low_detail_mode(self, mock_openai_client):
        """Test that images are sent with detail='low'"""
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "1"
        mock_response.usage.total_tokens = 100
        mock_response.usage.prompt_tokens = 80
        mock_response.usage.completion_tokens = 20
        mock_openai_client.chat.completions.create.return_value = mock_response

        with patch("services.ai_service.OpenAI", return_value=mock_openai_client):
            service = AIService()
            step = {"step_number": 1, "title": "Test", "explanation": "Test"}
            frames = [
                {"base64": "fake1", "timestamp": 1.0},
                {"base64": "fake2", "timestamp": 2.0},
            ]

            service.select_best_frame(step, frames)

            # Check that detail='low' was set
            assert mock_openai_client.chat.completions.create.called
            call_args = mock_openai_client.chat.completions.create.call_args

            if call_args:
                messages = call_args[1]["messages"]
                content = messages[0]["content"]

                # Find image entries
                image_entries = [
                    item for item in content if item.get("type") == "image_url"
                ]
                for img in image_entries:
                    assert img["image_url"]["detail"] == "low"

    def test_token_counting(self, mock_openai_client):
        """Test token counting functionality"""
        with patch("services.ai_service.OpenAI", return_value=mock_openai_client):
            service = AIService()

            # Test token counting
            text = "Hello, world!"
            tokens = service._count_tokens(text)

            assert tokens > 0
            assert isinstance(tokens, int)
