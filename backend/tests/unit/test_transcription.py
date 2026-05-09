"""
Tests for transcription.py
"""

import pytest
from unittest.mock import patch, MagicMock, mock_open  # noqa: F401
from pathlib import Path  # noqa: F401
import json

from services.transcription import TranscriptionService


class TestTranscriptionService:
    """Test suite for TranscriptionService"""

    def test_transcribe_happy_path(self, mock_whisper_model, tmp_path):
        """Test successful transcription"""
        with patch("whisper.load_model", return_value=mock_whisper_model):
            service = TranscriptionService()
            cache_path = tmp_path / "transcription.json"

            result = service.transcribe("fake_video.mp4", cache_path)

            assert "segments" in result
            assert "text" in result
            assert len(result["segments"]) == 2
            assert cache_path.exists()

    def test_transcribe_with_cache(self, mock_whisper_model, tmp_path):
        """Test transcription loading from cache"""
        cache_data = {
            "segments": [{"start": 0, "end": 5, "text": "Cached text"}],
            "text": "Cached text",
        }
        cache_path = tmp_path / "transcription.json"
        with open(cache_path, "w") as f:
            json.dump(cache_data, f)

        with patch("whisper.load_model", return_value=mock_whisper_model):
            service = TranscriptionService()
            result = service.transcribe("fake_video.mp4", cache_path)

            # Should load from cache, not call model
            assert result == cache_data
            assert not mock_whisper_model.transcribe.called

    def test_transcribe_missing_file(self, mock_whisper_model, tmp_path):
        """Test transcription with missing video file"""
        mock_whisper_model.transcribe.side_effect = Exception("File not found")

        with patch("whisper.load_model", return_value=mock_whisper_model):
            service = TranscriptionService()
            cache_path = tmp_path / "transcription.json"

            with pytest.raises(Exception):
                service.transcribe("nonexistent.mp4", cache_path)

    def test_transcribe_empty_audio(self, tmp_path):
        """Test transcription with silent/empty audio"""
        mock_model = MagicMock()
        mock_model.transcribe.return_value = {"segments": [], "text": ""}

        with patch("whisper.load_model", return_value=mock_model):
            service = TranscriptionService()
            cache_path = tmp_path / "transcription.json"

            result = service.transcribe("silent_video.mp4", cache_path)

            assert result["text"] == ""
            assert len(result["segments"]) == 0

    def test_get_full_transcript(self):
        """Test extracting full transcript from segments"""
        transcription = {
            "segments": [
                {"text": "First segment."},
                {"text": "Second segment."},
                {"text": "Third segment."},
            ]
        }

        full_text = TranscriptionService.get_full_transcript(transcription)

        assert full_text == "First segment. Second segment. Third segment."

    def test_get_full_transcript_empty(self):
        """Test extracting transcript from empty segments"""
        transcription = {"segments": []}

        full_text = TranscriptionService.get_full_transcript(transcription)

        assert full_text == ""
