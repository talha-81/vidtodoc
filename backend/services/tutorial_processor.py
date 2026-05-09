# Main tutorial processing orchestrator

from pathlib import Path  # noqa: F401
from typing import Dict, Any
from sqlalchemy.orm import Session
import uuid

from services.video_processor import VideoDownloader, FrameExtractor
from services.transcription import TranscriptionService
from services.ai_service import AIService
from services.html_generator import HTMLGenerator
from core.config import settings
from models import JobStatus
from repositories import JobRepository, TutorialRepository
from models.user_ai_settings import UserAISettings
from utils.logger import logger


class TutorialProcessor:
    """Orchestrates the complete tutorial generation process"""

    def __init__(
        self, youtube_url: str, job_id: str, db_session: Session, user_id: uuid.UUID
    ):
        """
        Initialize processor

        Args:
            youtube_url: YouTube video URL
            job_id: Unique job identifier
            db_session: Database session for persistence
            user_id: ID of the user creating the job
        """
        self.job_id = job_id
        self.user_id = user_id
        self.job_uuid = uuid.UUID(job_id)
        self.youtube_url = youtube_url
        self.db = db_session
        self.job_dir = settings.JOBS_DIR / job_id
        self.frames_dir = self.job_dir / "frames"
        self.output_dir = self.job_dir / "output"

        # Create directories
        self.frames_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Load user AI settings
        user_ai_settings = (
            db_session.query(UserAISettings)
            .filter(UserAISettings.user_id == user_id)
            .first()
        )

        # Initialize services
        # Use user's preferred Whisper model if available
        whisper_model = (
            user_ai_settings.whisper_model
            if user_ai_settings and user_ai_settings.whisper_model
            else None
        )
        self.transcription_service = TranscriptionService(model_name=whisper_model)

        self.ai_service = AIService(user_settings=user_ai_settings)

        self.video_path = None
        self.video_title = None
        self.video_duration = None  # Track video duration in seconds

    def process(self) -> Dict[str, Any]:
        """
        Orchestrate the complete tutorial generation workflow

        Workflow Design Rationale:
        This method coordinates 6 sequential steps that must execute in order
        because each step depends on outputs from previous steps:

        1. Download → Provides video file for transcription & frame extraction
        2. Transcribe → Provides text content for AI structuring
        3. Extract Frames → Provides visual candidates for step matching
        4. Structure → AI converts transcript into organized steps
        5. Match Frames → AI selects best frame for each step
        6. Generate HTML → Combines everything into final output

        Error Handling Strategy:
        - Any step failure stops the entire pipeline (fail-fast)
        - Status manager tracks progress for user feedback
        - Errors are logged and propagated to caller for proper handling
        - No partial results are returned (all-or-nothing approach)

        Returns:
            Tutorial data dictionary with all steps and matched frames
        """
        try:
            # Step 1: Download video from YouTube
            # Updates status to 0% - starting point
            self._download_video()

            # Step 2: Transcribe audio using Whisper
            # Updates status to 40% - transcription is time-intensive
            full_transcript = self._transcribe_audio()

            # Step 3: Extract frames at regular intervals
            # Updates status to 60% - frame extraction is I/O heavy
            all_frames = self._extract_frames()

            # Step 4: Structure tutorial using AI (GPT-4)
            # Updates status to 70% - AI processing begins
            tutorial_structure = self._structure_tutorial(full_transcript)

            # Step 5: Match frames to steps using AI vision
            # Updates status to 80% - most token-intensive operation
            tutorial_data = self._match_frames_to_steps(tutorial_structure, all_frames)

            # Step 6: Generate final HTML output
            # Updates status to 95% - final assembly
            html_path = self._generate_html(tutorial_data)

            # Save tutorial to database
            self._save_tutorial_to_database(tutorial_data, html_path)

            # Mark job as complete (100%) with video metadata
            JobRepository.complete_job(
                self.db,
                self.job_uuid,
                video_title=self.video_title,
                video_duration=self.video_duration,
            )

            return tutorial_data

        except Exception as e:
            logger.error(f"Error processing job {self.job_id}: {e}")
            JobRepository.fail_job(self.db, self.job_uuid, str(e))
            raise

    def _download_video(self) -> None:
        """
        Step 1: Download video from YouTube

        Uses yt-dlp to download the video in best quality.
        Updates job status to 'downloading'.

        Raises:
            Exception: If download fails or video info cannot be retrieved.
        """
        JobRepository.update_status(
            self.db, self.job_uuid, JobStatus.DOWNLOADING, 0, "Downloading video"
        )
        self.video_path, self.video_title, self.video_duration = (
            VideoDownloader.download(self.youtube_url, self.job_dir)
        )

    def _transcribe_audio(self) -> str:
        """
        Step 2: Transcribe audio from the downloaded video

        Uses OpenAI Whisper (via TranscriptionService) to convert speech to text.
        Updates job status to 'transcribing'.

        Returns:
            Full transcript text string.
        """
        JobRepository.update_status(
            self.db, self.job_uuid, JobStatus.PROCESSING, 40, "Transcribing audio"
        )
        transcription = self.transcription_service.transcribe(
            self.video_path, self.job_dir / "transcription_result.json"
        )
        return TranscriptionService.get_full_transcript(transcription)

    def _extract_frames(self) -> list:
        """
        Step 3: Extract frames from video

        Uses OpenCV (via FrameExtractor) to capture frames at fixed intervals.
        These frames become candidates for the visual step matching.
        Updates job status to 'structuring' (preparing for AI).

        Returns:
            List of paths to extracted frame files.
        """
        JobRepository.update_status(
            self.db, self.job_uuid, JobStatus.PROCESSING, 60, "Extracting frames"
        )
        frames = FrameExtractor.extract_frames(
            self.video_path, self.frames_dir, interval=settings.FRAME_INTERVAL
        )

        # Calculate video duration from frame timestamps
        if frames:
            self.video_duration = int(
                max(frame["timestamp"] for frame in frames) + settings.FRAME_INTERVAL
            )

        return frames

    def _structure_tutorial(self, full_transcript: str) -> Dict:
        """
        Step 4: Structure content using AI

        Sends transcript to GPT-4o-mini to organize it into logical steps.
        Updates job status to 'generating'.

        Args:
            full_transcript: Full text of the video audio

        Returns:
            Dictionary containing title, summary, and list of steps (without images yet).
        """
        JobRepository.update_status(
            self.db, self.job_uuid, JobStatus.PROCESSING, 70, "Structuring tutorial"
        )
        return self.ai_service.structure_tutorial(full_transcript)

    def _generate_html(self, tutorial_data: Dict) -> Path:
        """
        Step 6: Generate final HTML output

        Creates a standalone HTML file with embedded images and styles.
        Updates job status to 'completed'.

        Args:
            tutorial_data: Complete tutorial data

        Returns:
            Path to the generated HTML file.
        """
        JobRepository.update_status(
            self.db, self.job_uuid, JobStatus.PROCESSING, 95, "Generating HTML"
        )
        return HTMLGenerator.generate(
            tutorial_data, self.youtube_url, self.output_dir / "tutorial.html"
        )

    def _save_tutorial_to_database(self, tutorial_data: Dict, html_path: Path):
        """Save tutorial and steps to database"""
        # Create tutorial
        tutorial = TutorialRepository.create_tutorial(
            self.db,
            job_id=self.job_uuid,
            title=tutorial_data.get("title", "Untitled Tutorial"),
            transcript=tutorial_data.get("transcript", ""),
            html_path=str(html_path),
            description=tutorial_data.get("description"),
            summary=tutorial_data.get("summary"),
        )

        # Prepare steps data
        steps_data = []
        for step in tutorial_data.get("steps", []):
            # Convert absolute frame path to relative path for frontend
            frame_path = step.get("frame")
            if frame_path:
                # Convert C:\...\jobs\{job_id}\frames\file.jpg -> /jobs/{job_id}/frames/file.jpg
                frame_path_obj = Path(frame_path)
                try:
                    # Get relative path from JOBS_DIR and add /jobs/ prefix
                    relative_path = "/jobs/" + str(
                        frame_path_obj.relative_to(settings.JOBS_DIR)
                    ).replace("\\", "/")
                except ValueError:
                    # If not relative to JOBS_DIR, use as-is
                    relative_path = str(frame_path)
            else:
                relative_path = None

            # Calculate timestamp_seconds if not present
            timestamp_value = step.get("timestamp_seconds") or step.get("timestamp", 0)
            if isinstance(timestamp_value, str):
                # Convert HH:MM:SS or MM:SS to seconds
                try:
                    parts = timestamp_value.split(":")
                    if len(parts) == 3:  # HH:MM:SS
                        hours, minutes, seconds = map(float, parts)
                        timestamp_seconds = hours * 3600 + minutes * 60 + seconds
                    elif len(parts) == 2:  # MM:SS
                        minutes, seconds = map(float, parts)
                        timestamp_seconds = minutes * 60 + seconds
                    else:
                        timestamp_seconds = float(timestamp_value)
                except Exception:
                    timestamp_seconds = 0.0
            else:
                timestamp_seconds = float(timestamp_value) if timestamp_value else 0.0

            steps_data.append(
                {
                    "step_number": step["step_number"],
                    "timestamp": step["timestamp"],
                    "timestamp_seconds": timestamp_seconds,
                    "title": step["title"],
                    "description": step.get(
                        "explanation", ""
                    ),  # AI returns 'explanation', not 'description'
                    "image_path": relative_path,
                }
            )

        # Create steps
        if steps_data:
            TutorialRepository.create_tutorial_steps(self.db, tutorial.id, steps_data)

        logger.info(
            f"Saved tutorial {tutorial.id} with {len(steps_data)} steps to database"
        )

    def _match_frames_to_steps(
        self, tutorial_structure: Dict, all_frames: list
    ) -> Dict:
        """
        Match frames to tutorial steps using AI

        Args:
            tutorial_structure: Structured tutorial data
            all_frames: List of all extracted frames

        Returns:
            Tutorial with matched frames
        """
        steps_with_frames = []
        total_steps = len(tutorial_structure["steps"])

        for step in tutorial_structure["steps"]:
            processed_step = self._process_single_step(step, all_frames, total_steps)
            if processed_step:
                steps_with_frames.append(processed_step)

        return {**tutorial_structure, "steps": steps_with_frames}

    def _process_single_step(
        self, step: Dict, all_frames: list, total_steps: int
    ) -> Dict:
        """
        Process a single step to find the best matching frame

        Frame Selection Strategy:
        Instead of sending ALL frames to AI (expensive), we:
        1. Assume steps occur chronologically in the video
        2. Divide video timeline into equal segments (one per step)
        3. Extract candidate frames only from the relevant segment
        4. Send limited candidates to AI for final selection

        This reduces token costs dramatically:
        - Without segmentation: 100 frames × 85 tokens = 8,500 tokens per step
        - With segmentation: 3 frames × 85 tokens = 255 tokens per step
        - Savings: 97% reduction in frame selection costs!
        """
        # Convert 1-indexed step number to 0-indexed array position
        step_index = step["step_number"] - 1

        # Calculate time range for this step based on video timeline
        # Example: Step 2 of 5 steps → frames from 20% to 40% of video
        # Rationale: Assumes tutorial steps follow video chronology
        start_idx = int((step_index / total_steps) * len(all_frames))
        end_idx = int(((step_index + 1) / total_steps) * len(all_frames))

        # Select evenly distributed candidates from this time range
        # MAX_CANDIDATE_FRAMES (typically 3) balances:
        # - Quality: More options = better frame selection
        # - Cost: Fewer frames = lower token usage
        # - Speed: Fewer API calls = faster processing
        num_candidates = min(settings.MAX_CANDIDATE_FRAMES, end_idx - start_idx)
        if num_candidates > 0:
            # Use step_size to evenly distribute candidates across time range
            # Example: 30 frames in range, 3 candidates → pick every 10th frame
            step_size = max(1, (end_idx - start_idx) // num_candidates)
            candidate_frames = all_frames[start_idx:end_idx:step_size]
            # Explicitly limit to MAX_CANDIDATE_FRAMES (safety check)
            candidate_frames = candidate_frames[: settings.MAX_CANDIDATE_FRAMES]
        else:
            # Edge case: Very short video or many steps
            # Fallback to first frame rather than failing
            candidate_frames = all_frames[:1] if all_frames else []

        # Validate we have frames to work with
        if not candidate_frames:
            logger.warning(f"No frames available for step {step['step_number']}")
            return None

        # Use AI to select the best frame from candidates
        # This is where the actual token cost occurs (85 tokens per image)
        best_frame = self.ai_service.select_best_frame(step, candidate_frames)

        # Merge step data with selected frame information
        # Spread operator (**step) preserves all original step fields
        return {
            **step,
            "frame": best_frame["path"],  # File path for HTML embedding
            "timestamp": best_frame["timestamp"],  # For video player sync
        }
