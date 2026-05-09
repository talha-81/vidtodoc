# Audio transcription service using Whisper
import json

from pathlib import Path
from typing import Dict, Any

from core.config import settings
from utils.logger import logger


class TranscriptionService:
    """Handles audio transcription using Whisper"""

    def __init__(self, model_name: str = None):
        """Initialize Whisper model"""
        import whisper

        self.model_name = model_name if model_name else settings.WHISPER_MODEL
        logger.info(f"Loading Whisper model: {self.model_name}")
        self.model = whisper.load_model(self.model_name)

    def transcribe(self, video_path: str, cache_path: Path) -> Dict[str, Any]:
        """
        Transcribe video audio

        Args:
            video_path: Path to video file
            cache_path: Path to cache transcription result

        Returns:
            Transcription result dictionary
        """
        # Check cache
        if cache_path.exists():
            logger.info("Loading cached transcription")
            with open(cache_path, "r", encoding="utf-8") as f:
                return json.load(f)

        # Transcribe
        logger.info("Transcribing audio...")
        result = self.model.transcribe(video_path)

        # Cache result
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=4)

        logger.info(f"Transcription completed: {len(result['segments'])} segments")

        return result

    @staticmethod
    def get_full_transcript(transcription: Dict[str, Any]) -> str:
        """
        Extract full transcript text from transcription result

        Args:
            transcription: Whisper transcription result

        Returns:
            Full transcript as string
        """
        return " ".join([seg["text"] for seg in transcription["segments"]])
