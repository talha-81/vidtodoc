# Video processing service for downloading and extracting frames
import os  # noqa: F401
import yt_dlp
import cv2
import numpy as np
import base64
from typing import List, Dict
from pathlib import Path

from core.config import settings
from utils.logger import logger


class VideoDownloader:
    """Handles YouTube video downloading"""

    @staticmethod
    def download(video_url: str, output_dir: Path) -> tuple[str, str]:
        """
        Download YouTube video

        Args:
            video_url: YouTube video URL
            output_dir: Directory to save video

        Returns:
            Tuple of (video_path, video_title)
        """
        ydl_opts = {
            "format": "bestvideo[height<=1080][ext=mp4][vcodec^=avc]+bestaudio[ext=m4a]/best[ext=mp4]/best",
            "outtmpl": str(output_dir / "downloaded_video.%(ext)s"),
            "quiet": True,
            "nocheckcertificate": True,
            "ignoreerrors": False,
            "no_warnings": True,
            "default_search": "auto",
            "source_address": "0.0.0.0",
            # Use Android client to avoid 403 Forbidden errors
            "extractor_args": {
                "youtube": {
                    "player_client": ["android", "web"],
                    "player_skip": ["webpage", "configs", "js"],
                    "include_live_dash": False,
                }
            },
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info_dict = ydl.extract_info(video_url, download=False)
                video_duration = info_dict.get("duration")
                video_title = info_dict.get("title", "Unknown Title")
                video_extension = info_dict.get("ext", "mp4")
                output_file = output_dir / f"downloaded_video.{video_extension}"

                video_path = output_file.resolve()

                if not video_path.exists():
                    logger.info(f"Downloading video: {video_title} ({video_duration}s)")
                    ydl.download([video_url])
                else:
                    logger.info(f"Video already exists: {video_title}")

                return str(video_path), video_title, video_duration

        except Exception as e:
            logger.error(f"Error downloading video: {e}")
            raise Exception(f"Error downloading video: {str(e)}")


class FrameExtractor:
    """Handles frame extraction from videos"""

    @staticmethod
    def extract_frames(
        video_path: str, output_dir: Path, interval: int = settings.FRAME_INTERVAL
    ) -> List[Dict]:
        """
        Extract frames from video at regular intervals

        Args:
            video_path: Path to video file
            output_dir: Directory to save frames
            interval: Interval in seconds between frames

        Returns:
            List of frame data dictionaries
        """
        output_dir.mkdir(exist_ok=True)

        video = cv2.VideoCapture(video_path)
        fps = video.get(cv2.CAP_PROP_FPS)
        duration = video.get(cv2.CAP_PROP_FRAME_COUNT) / fps

        frames_data = []

        logger.info(
            f"Extracting frames (duration: {duration:.2f}s, interval: {interval}s)"
        )

        for t in np.arange(0, duration, interval):
            video.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
            ret, frame = video.read()

            if ret:
                # Resize frame for token efficiency
                height, width = frame.shape[:2]
                max_dimension = 512

                if max(height, width) > max_dimension:
                    scale = max_dimension / max(height, width)
                    new_width = int(width * scale)
                    new_height = int(height * scale)
                    frame = cv2.resize(
                        frame, (new_width, new_height), interpolation=cv2.INTER_AREA
                    )

                frame_path = output_dir / f"frame_{t:.2f}.jpg"
                cv2.imwrite(str(frame_path), frame)

                # Encode with compression
                encode_params = [cv2.IMWRITE_JPEG_QUALITY, 85]
                _, buffer = cv2.imencode(".jpg", frame, encode_params)
                frame_base64 = base64.b64encode(buffer).decode("utf-8")

                if len(frames_data) == 0:
                    logger.info(
                        f"Image optimization: {width}x{height} → {frame.shape[1]}x{frame.shape[0]}, base64: {len(frame_base64)} chars (~{len(frame_base64) / 1024:.1f}KB)"
                    )

                frames_data.append(
                    {"timestamp": t, "path": str(frame_path), "base64": frame_base64}
                )

        video.release()
        logger.info(f"Extracted {len(frames_data)} frames")

        return frames_data
