import sys
import os
from unittest.mock import MagicMock, patch

# Add backend to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from services.ai_service import AIService


def test_token_counting():
    """Test that token counting works"""
    print("Testing token counting...")

    with patch("services.ai_service.OpenAI"):
        service = AIService()

        # Test token counting
        text = "Hello, world!"
        tokens = service._count_tokens(text)
        print(f"  '{text}' = {tokens} tokens")
        assert tokens > 0, "Token count should be positive"

        # Longer text should have more tokens
        long_text = "This is a much longer piece of text that should have more tokens."
        long_tokens = service._count_tokens(long_text)
        print(f"  Longer text = {long_tokens} tokens")
        assert long_tokens > tokens, "Longer text should have more tokens"

    print("✓ Token counting works!\n")


def test_caching():
    """Test that caching prevents redundant API calls"""
    print("Testing caching...")

    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[
        0
    ].message.content = '{"title": "Test", "introduction": "Test intro", "steps": [{"step_number": 1, "title": "Step 1", "explanation": "Test step"}]}'
    mock_response.usage.completion_tokens = 50
    mock_response.usage.total_tokens = 100
    mock_client.chat.completions.create.return_value = mock_response

    with patch("services.ai_service.OpenAI", return_value=mock_client):
        service = AIService()

        # First call - should hit API
        result1 = service.structure_tutorial("Test transcript")
        assert mock_client.chat.completions.create.call_count == 1
        print("  First call: API called (call count: 1)")

        # Second call with same input - should use cache
        result2 = service.structure_tutorial("Test transcript")
        assert mock_client.chat.completions.create.call_count == 1  # Still 1!
        print("  Second call: Cache used (call count still: 1)")

        # Results should be identical
        assert result1 == result2
        print(f"  Results match: {result1 == result2}")

    print("✓ Caching works!\n")


def test_low_detail_images():
    """Test that select_best_frame uses detail='low'"""
    print("Testing low-detail image mode...")

    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = "1"
    mock_response.usage.total_tokens = 100
    mock_client.chat.completions.create.return_value = mock_response

    with patch("services.ai_service.OpenAI", return_value=mock_client):
        service = AIService()

        step = {
            "step_number": 1,
            "title": "Test Step",
            "explanation": "Test explanation",
        }

        frames = [
            {"base64": "fake_base64_1", "timestamp": 1.0},
            {"base64": "fake_base64_2", "timestamp": 2.0},
        ]

        _result = service.select_best_frame(step, frames)

        # Check that API was called
        assert mock_client.chat.completions.create.called

        # Get the call arguments
        call_args = mock_client.chat.completions.create.call_args
        messages = call_args[1]["messages"]
        content = messages[0]["content"]

        # Find image_url entries
        image_entries = [item for item in content if item.get("type") == "image_url"]

        # Verify all images have detail="low"
        for img in image_entries:
            detail = img["image_url"].get("detail")
            print(f"  Image detail setting: {detail}")
            assert detail == "low", "Images should use detail='low'"

    print("✓ Low-detail mode enabled!\n")


if __name__ == "__main__":
    try:
        test_token_counting()
        test_caching()
        test_low_detail_images()

        print("=" * 50)
        print("ALL TESTS PASSED!")
        print("=" * 50)

    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback

        traceback.print_exc()
