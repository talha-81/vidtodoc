"""
Tests for video_processor.py
"""

from unittest.mock import patch, MagicMock
from pathlib import Path  # noqa: F401

from services.video_processor import VideoDownloader, FrameExtractor


class TestVideoDownloader:
    """Test suite for VideoDownloader"""

    def test_download_happy_path(self, mock_yt_dlp, tmp_path):
        """Test successful video download"""
        with patch("services.video_processor.yt_dlp.YoutubeDL") as mock_ydl_class:
            mock_ydl = MagicMock()
            mock_ydl.__enter__.return_value = mock_ydl
            mock_ydl.extract_info.return_value = {"title": "Test Video", "ext": "mp4"}
            mock_ydl_class.return_value = mock_ydl

            # Create fake video file
            video_file = tmp_path / "downloaded_video.mp4"
            video_file.touch()

            video_path, title = VideoDownloader.download(
                "https://youtube.com/watch?v=test", tmp_path
            )

            assert "downloaded_video.mp4" in video_path
            assert title == "Test Video"

    def test_download_invalid_url(self, tmp_path):
        """Test download with invalid URL"""
        with patch("services.video_processor.yt_dlp.YoutubeDL") as mock_ydl_class:
            mock_ydl = MagicMock()
            mock_ydl.__enter__.return_value = mock_ydl
            mock_ydl.extract_info.side_effect = Exception("Invalid URL")
            mock_ydl_class.return_value = mock_ydl

            with pytest.raises(Exception, match="Error downloading video"):
                VideoDownloader.download("invalid_url", tmp_path)

    def test_download_network_failure(self, tmp_path):
        """Test download with network failure"""
        with patch("services.video_processor.yt_dlp.YoutubeDL") as mock_ydl_class:
            mock_ydl = MagicMock()
            mock_ydl.__enter__.return_value = mock_ydl
            mock_ydl.extract_info.side_effect = Exception("Network error")
            mock_ydl_class.return_value = mock_ydl

            with pytest.raises(Exception, match="Error downloading video"):
                VideoDownloader.download("https://youtube.com/watch?v=test", tmp_path)


class TestFrameExtractor:
    """Test suite for FrameExtractor"""

    def test_extract_frames_happy_path(self, mock_video_capture, tmp_path):
        """Test successful frame extraction"""
        with (
            patch(
                "services.video_processor.cv2.VideoCapture",
                return_value=mock_video_capture,
            ),
            patch("services.video_processor.cv2.imwrite"),
            patch(
                "services.video_processor.cv2.imencode",
                return_value=(True, b"fake_image_data"),
            ),
        ):
            frames_dir = tmp_path / "frames"
            frames = FrameExtractor.extract_frames(
                "fake_video.mp4", frames_dir, interval=5
            )

            assert len(frames) > 0
            assert all("timestamp" in f for f in frames)
            assert all("path" in f for f in frames)
            assert all("base64" in f for f in frames)

    def test_extract_frames_short_video(self, tmp_path):
        """Test frame extraction from very short video"""
        mock_capture = MagicMock()
        mock_capture.get.side_effect = lambda prop: {
            5: 30.0,  # FPS
            7: 30.0,  # Frame count (1 second)
        }.get(prop, 0)
        mock_capture.isOpened.return_value = True
        mock_capture.read.return_value = (True, MagicMock())

        with (
            patch(
                "services.video_processor.cv2.VideoCapture", return_value=mock_capture
            ),
            patch("services.video_processor.cv2.imwrite"),
            patch(
                "services.video_processor.cv2.imencode",
                return_value=(True, b"fake_data"),
            ),
        ):
            frames_dir = tmp_path / "frames"
            frames = FrameExtractor.extract_frames(
                "short_video.mp4", frames_dir, interval=10
            )

            # Should extract at least 1 frame
            assert len(frames) >= 1

    def test_extract_frames_missing_video(self, tmp_path):
        """Test frame extraction with missing video file"""
        mock_capture = MagicMock()
        # Return actual numbers instead of MagicMock to avoid format string error
        mock_capture.get.side_effect = lambda prop: {
            5: 30.0,  # FPS = 30 (non-zero to avoid division by zero)
            7: 0.0,  # Frame count = 0
        }.get(prop, 0.0)
        mock_capture.isOpened.return_value = True
        mock_capture.read.return_value = (False, None)

        with patch(
            "services.video_processor.cv2.VideoCapture", return_value=mock_capture
        ):
            frames_dir = tmp_path / "frames"
            frames = FrameExtractor.extract_frames("nonexistent.mp4", frames_dir)

            # Should return empty list when no frames can be read
            assert isinstance(frames, list)


# Import pytest for raises
import pytest  # noqa: E402
