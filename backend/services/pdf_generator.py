# PDF generation service for tutorials

import os
import base64
import pdfkit
import platform
from pathlib import Path
from typing import Dict, Any, Optional

from core.config import settings
from utils.logger import logger


class PDFGenerator:
    """Generates PDF versions of tutorials"""

    @staticmethod
    def generate(tutorial_data: Dict[str, Any], job_dir: Path) -> Path:
        """
        Generate PDF tutorial

        Args:
            tutorial_data: Tutorial structure data
            job_dir: Job directory containing frames

        Returns:
            Path to generated PDF file
        """
        logger.info("Generating PDF tutorial")

        # Generate HTML for PDF
        pdf_html = PDFGenerator._build_pdf_html(tutorial_data, job_dir)

        # Convert to PDF
        pdf_path = job_dir / "output" / "tutorial.pdf"
        PDFGenerator._convert_to_pdf(pdf_html, pdf_path)

        return pdf_path

    @staticmethod
    def _build_pdf_html(tutorial_data: Dict[str, Any], job_dir: Path) -> str:
        """
        Build HTML optimized for PDF conversion with embedded images

        Combines the base template, CSS styles, and content blocks into a single string.

        Args:
            tutorial_data: Tutorial data dictionary containing title, steps, etc.
            job_dir: Path to the job directory containing resources

        Returns:
            Complete HTML string ready for PDF conversion
        """
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{tutorial_data["title"]}</title>
    <style>
        {PDFGenerator._get_pdf_styles()}
    </style>
</head>
<body>
    <div class="header">
        <h1>{tutorial_data["title"]}</h1>
        <p>📚 AI-Generated Step-by-Step Tutorial</p>
        {f'<p class="video-link"><a href="{tutorial_data.get("youtube_url", "")}" target="_blank">🎥 Watch Original Video</a></p>' if tutorial_data.get("youtube_url") else ""}
    </div>
    
    <div class="intro">
        <h2>📖 Introduction</h2>
        <p>{tutorial_data["introduction"]}</p>
    </div>
"""

        # Add steps with embedded images
        for step in tutorial_data["steps"]:
            html += PDFGenerator._build_pdf_step(step, tutorial_data)

        html += """
    <div class="footer">
        <p><strong>Generated with YouTube to Tutorial Converter</strong></p>
        <p>Powered by AI • FastAPI • Streamlit • OpenAI</p>
    </div>
</body>
</html>
"""

        return html

    @staticmethod
    def _build_pdf_step(step: Dict[str, Any], tutorial_data: Dict[str, Any]) -> str:
        """
        Build HTML for a single PDF step with embedded image

        Handles base64 image embedding and timestamp link generation.

        Args:
            step: Dictionary containing step details (number, title, explanation)
            tutorial_data: Full tutorial data (used for YouTube URL context)

        Returns:
            HTML string for the single step component
        """
        # Embed image as base64
        img_src = ""
        image_path = Path(step["frame"])

        try:
            if image_path.exists():
                with open(image_path, "rb") as img_file:
                    img_data = base64.b64encode(img_file.read()).decode("utf-8")
                    img_src = f"data:image/jpeg;base64,{img_data}"
            else:
                logger.warning(f"Image not found: {image_path}")
        except Exception as e:
            logger.error(f"Error loading image {image_path}: {e}")

        img_html = (
            f'<img src="{img_src}" alt="Step {step["step_number"]}" class="step-image">'
            if img_src
            else '<p style="color: #999;">Image not available</p>'
        )

        # Handle timestamp - could be float (seconds) or string (HH:MM:SS)
        timestamp = step["timestamp"]
        timestamp_seconds = step.get("timestamp_seconds", 0)
        if isinstance(timestamp, str):
            # Convert HH:MM:SS to seconds for display
            try:
                parts = timestamp.split(":")
                if len(parts) == 3:
                    hours, minutes, seconds = map(float, parts)
                    timestamp_seconds = hours * 3600 + minutes * 60 + seconds
                else:
                    timestamp_seconds = 0
            except Exception:
                timestamp_seconds = 0
        elif isinstance(timestamp, (int, float)):
            timestamp_seconds = timestamp

        # Build clickable timestamp link
        youtube_url = tutorial_data.get("youtube_url", "")
        if youtube_url and timestamp_seconds:
            timestamp_link = f'<a href="{youtube_url}&t={int(timestamp_seconds)}s" target="_blank" style="color: #667eea; text-decoration: none;">⏱️ Video Timestamp: {timestamp_seconds:.2f}s</a>'
        else:
            timestamp_link = f"⏱️ Video Timestamp: {timestamp_seconds:.2f}s"

        return f"""
    <div class="step">
        <div class="step-header">
            <div class="step-number">{step["step_number"]}</div>
            <h2 class="step-title">{step["title"]}</h2>
        </div>
        <div class="step-explanation">{step["explanation"]}</div>
        {img_html}
        <div class="timestamp">{timestamp_link}</div>
    </div>
"""

    @staticmethod
    def _get_pdf_styles() -> str:
        """Get CSS styles optimized for PDF"""
        return """
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; background: white; }
        .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: black; padding: 40px; text-align: center; margin-bottom: 30px; page-break-after: avoid; }
        .header h1 { margin: 0; font-size: 2.2em; font-weight: bold; margin-bottom: 10px; }
        .intro { background: #f8f9fa; padding: 25px; margin-bottom: 30px; border-left: 5px solid #667eea; page-break-inside: avoid; }
        .step { background: white; padding: 25px; margin-bottom: 30px; border: 1px solid #e0e0e0; border-left: 5px solid #667eea; page-break-inside: avoid; }
        .step-header { display: flex; align-items: flex-start; margin-bottom: 20px; }
        .step-number { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: black; width: 45px; height: 45px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1.3em; font-weight: bold; margin-right: 20px; }
        .step-image { width: 100%; max-width: 100%; height: auto; border-radius: 8px; margin-top: 20px; margin-bottom: 15px; display: block; page-break-inside: avoid; }
        .timestamp { background: #e9ecef; padding: 10px 15px; border-radius: 5px; font-size: 0.95em; color: #6c757d; }
        .footer { text-align: center; margin-top: 40px; padding-top: 20px; border-top: 2px solid #667eea; color: #6c757d; font-size: 0.9em; }
"""

    @staticmethod
    def _convert_to_pdf(html_content: str, output_path: Path) -> None:
        """
        Convert HTML string to PDF file using pdfkit/wkhtmltopdf

        Applies page settings (A4, margins) and handles Windows/Linux configuration.

        Args:
            html_content: Source HTML string to convert
            output_path: Destination filesystem path for the PDF

        Raises:
            Exception: If wkhtmltopdf is not found or conversion fails
        """
        options = {
            "page-size": settings.PDF_PAGE_SIZE,
            "margin-top": settings.PDF_MARGIN,
            "margin-right": settings.PDF_MARGIN,
            "margin-bottom": settings.PDF_MARGIN,
            "margin-left": settings.PDF_MARGIN,
            "encoding": "UTF-8",
            "enable-local-file-access": None,
            "no-outline": None,
            "print-media-type": None,
            "minimum-font-size": 12,
            "dpi": settings.PDF_DPI,
            "quiet": "",
        }

        # Detect wkhtmltopdf
        config = PDFGenerator._get_wkhtmltopdf_config()

        try:
            if config:
                pdfkit.from_string(
                    html_content,
                    str(output_path),
                    options=options,
                    configuration=config,
                )
            else:
                pdfkit.from_string(html_content, str(output_path), options=options)

            logger.info(f"PDF created successfully: {output_path}")

        except Exception as e:
            error_msg = str(e)
            logger.error(f"PDF generation error: {error_msg}")

            if (
                "wkhtmltopdf" in error_msg.lower()
                or "no such file" in error_msg.lower()
            ):
                raise Exception(
                    "wkhtmltopdf not found. Please install from https://wkhtmltopdf.org/downloads.html"
                )
            else:
                raise Exception(f"PDF generation failed: {error_msg}")

    @staticmethod
    def _get_wkhtmltopdf_config() -> Optional[pdfkit.configuration]:
        """
        Detect wkhtmltopdf configuration

        Returns:
            pdfkit configuration or None
        """
        if platform.system() == "Windows":
            possible_paths = [
                r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe",
                r"C:\Program Files (x86)\wkhtmltopdf\bin\wkhtmltopdf.exe",
            ]

            for path in possible_paths:
                if os.path.exists(path):
                    logger.info(f"Found wkhtmltopdf at: {path}")
                    return pdfkit.configuration(wkhtmltopdf=path)

        return None
