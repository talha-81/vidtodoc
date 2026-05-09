"""
Tests for tutorial_processor.py
"""

from unittest.mock import patch, MagicMock, Mock  # noqa: F401
from pathlib import Path

from services.tutorial_processor import TutorialProcessor


class TestTutorialProcessor:
    """Test suite for TutorialProcessor"""

    def test_init(self, tmp_path):
        """Test processor initialization"""
        with (
            patch("services.tutorial_processor.settings") as mock_settings,
            patch("services.tutorial_processor.AIService"),
            patch("services.tutorial_processor.TranscriptionService"),
        ):
            mock_settings.JOBS_DIR = tmp_path

            processor = TutorialProcessor(
                "https://youtube.com/watch?v=test", "test_job_123"
            )

            assert processor.job_id == "test_job_123"
            assert processor.youtube_url == "https://youtube.com/watch?v=test"
            assert processor.job_dir.exists()
            assert processor.frames_dir.exists()
            assert processor.output_dir.exists()

    def test_download_video(self, tmp_path):
        """Test video download step"""
        with (
            patch("services.tutorial_processor.settings") as mock_settings,
            patch("services.tutorial_processor.VideoDownloader") as mock_downloader,
            patch("services.tutorial_processor.AIService"),
            patch("services.tutorial_processor.TranscriptionService"),
        ):
            mock_settings.JOBS_DIR = tmp_path
            mock_downloader.download.return_value = ("/path/to/video.mp4", "Test Video")

            processor = TutorialProcessor("https://youtube.com/watch?v=test", "job1")
            processor._download_video()

            assert processor.video_path == "/path/to/video.mp4"
            assert processor.video_title == "Test Video"
            assert mock_downloader.download.called

    def test_transcribe_audio(self, tmp_path, mock_whisper_model):
        """Test audio transcription step"""
        with (
            patch("services.tutorial_processor.settings") as mock_settings,
            patch(
                "whisper.load_model",
                return_value=mock_whisper_model,
            ),
            patch("services.tutorial_processor.AIService"),
            patch(
                "services.tutorial_processor.TranscriptionService"
            ) as MockTranscriptionService,
        ):
            mock_settings.JOBS_DIR = tmp_path

            # Setup mock transcription service
            mock_service_instance = MockTranscriptionService.return_value
            mock_service_instance.transcribe.return_value = {"text": "Test transcript"}
            MockTranscriptionService.get_full_transcript.return_value = (
                "Test transcript"
            )

            processor = TutorialProcessor("https://youtube.com/watch?v=test", "job1")
            processor.video_path = "/path/to/video.mp4"

            transcript = processor._transcribe_audio()

            assert transcript == "Test transcript"

    def test_extract_frames(self, tmp_path):
        """Test frame extraction step"""
        with (
            patch("services.tutorial_processor.settings") as mock_settings,
            patch("services.tutorial_processor.FrameExtractor") as mock_extractor,
            patch("services.tutorial_processor.AIService"),
            patch("services.tutorial_processor.TranscriptionService"),
        ):
            mock_settings.JOBS_DIR = tmp_path
            mock_settings.FRAME_INTERVAL = 10
            mock_extractor.extract_frames.return_value = [
                {"timestamp": 0.0, "path": "/frame1.jpg", "base64": "fake1"},
                {"timestamp": 10.0, "path": "/frame2.jpg", "base64": "fake2"},
            ]

            processor = TutorialProcessor("https://youtube.com/watch?v=test", "job1")
            processor.video_path = "/path/to/video.mp4"

            frames = processor._extract_frames()

            assert len(frames) == 2
            assert frames[0]["timestamp"] == 0.0

    def test_structure_tutorial(self, tmp_path, mock_openai_client):
        """Test tutorial structuring step"""
        with (
            patch("services.tutorial_processor.settings") as mock_settings,
            patch("services.ai_service.OpenAI", return_value=mock_openai_client),
            patch("services.tutorial_processor.AIService") as MockAIService,
            patch("services.tutorial_processor.TranscriptionService"),
        ):
            mock_settings.JOBS_DIR = tmp_path

            # Setup mock AI service
            mock_ai_instance = MockAIService.return_value
            mock_ai_instance.structure_tutorial.return_value = {
                "title": "Test",
                "steps": [],
            }

            processor = TutorialProcessor("https://youtube.com/watch?v=test", "job1")

            result = processor._structure_tutorial("Test transcript")

            assert "title" in result
            assert "steps" in result

    def test_generate_html(self, tmp_path):
        """Test HTML generation step"""
        with (
            patch("services.tutorial_processor.settings") as mock_settings,
            patch("services.tutorial_processor.HTMLGenerator") as mock_html,
            patch("services.tutorial_processor.AIService"),
            patch("services.tutorial_processor.TranscriptionService"),
        ):
            mock_settings.JOBS_DIR = tmp_path
            mock_html.generate.return_value = Path("/output/tutorial.html")

            processor = TutorialProcessor("https://youtube.com/watch?v=test", "job1")

            tutorial_data = {"title": "Test", "introduction": "Intro", "steps": []}
            html_path = processor._generate_html(tutorial_data)

            assert html_path == Path("/output/tutorial.html")
            assert mock_html.generate.called

    def test_match_frames_to_steps(self, tmp_path, mock_openai_client):
        """Test frame matching to steps"""
        with (
            patch("services.tutorial_processor.settings") as mock_settings,
            patch("services.ai_service.OpenAI", return_value=mock_openai_client),
            patch("services.tutorial_processor.AIService") as MockAIService,
            patch("services.tutorial_processor.TranscriptionService"),
        ):
            mock_settings.JOBS_DIR = tmp_path
            mock_settings.MAX_CANDIDATE_FRAMES = 3

            # Setup mock AI service
            mock_ai_instance = MockAIService.return_value
            mock_ai_instance.select_best_frame.return_value = {
                "path": "/frame1.jpg",
                "timestamp": 0.0,
            }

            processor = TutorialProcessor("https://youtube.com/watch?v=test", "job1")

            tutorial_structure = {
                "title": "Test",
                "introduction": "Intro",
                "steps": [
                    {
                        "step_number": 1,
                        "title": "Step 1",
                        "explanation": "Explanation 1",
                    },
                    {
                        "step_number": 2,
                        "title": "Step 2",
                        "explanation": "Explanation 2",
                    },
                ],
            }

            all_frames = [
                {"timestamp": 0.0, "path": "/frame1.jpg", "base64": "fake1"},
                {"timestamp": 5.0, "path": "/frame2.jpg", "base64": "fake2"},
                {"timestamp": 10.0, "path": "/frame3.jpg", "base64": "fake3"},
            ]

            result = processor._match_frames_to_steps(tutorial_structure, all_frames)

            assert "steps" in result
            assert len(result["steps"]) == 2
            assert "frame" in result["steps"][0]
            assert "timestamp" in result["steps"][0]

    def test_match_frames_no_frames(self, tmp_path, mock_openai_client):
        """Test frame matching with no available frames"""
        with (
            patch("services.tutorial_processor.settings") as mock_settings,
            patch("services.ai_service.OpenAI", return_value=mock_openai_client),
            patch("services.tutorial_processor.AIService"),
            patch("services.tutorial_processor.TranscriptionService"),
        ):
            mock_settings.JOBS_DIR = tmp_path
            mock_settings.MAX_CANDIDATE_FRAMES = 3

            processor = TutorialProcessor("https://youtube.com/watch?v=test", "job1")

            tutorial_structure = {
                "title": "Test",
                "introduction": "Intro",
                "steps": [
                    {"step_number": 1, "title": "Step 1", "explanation": "Explanation"}
                ],
            }

            result = processor._match_frames_to_steps(tutorial_structure, [])

            # Should handle empty frames gracefully
            assert "steps" in result

    def test_process_error_handling(self, tmp_path):
        """Test error handling in process method"""
        with (
            patch("services.tutorial_processor.settings") as mock_settings,
            patch("services.tutorial_processor.VideoDownloader") as mock_downloader,
            patch("services.tutorial_processor.AIService"),
            patch("services.tutorial_processor.TranscriptionService"),
        ):
            mock_settings.JOBS_DIR = tmp_path
            mock_downloader.download.side_effect = Exception("Download failed")

            processor = TutorialProcessor("https://youtube.com/watch?v=test", "job1")

            try:
                processor.process()
                assert False, "Should have raised exception"
            except Exception as e:
                assert "Download failed" in str(e)
