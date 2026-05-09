# HTML generation service for tutorials

from pathlib import Path
from typing import Dict, Any

from utils.logger import logger


class HTMLGenerator:
    """Generates HTML tutorial pages"""

    @staticmethod
    def generate(
        tutorial_data: Dict[str, Any], youtube_url: str, output_path: Path
    ) -> Path:
        """
        Generate HTML tutorial

        Args:
            tutorial_data: Tutorial structure data
            youtube_url: Original YouTube URL
            output_path: Path to save HTML file

        Returns:
            Path to generated HTML file
        """
        logger.info(f"Generating HTML tutorial: {output_path}")

        html_content = HTMLGenerator._build_html(tutorial_data, youtube_url)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)

        return output_path

    @staticmethod
    def _build_html(tutorial_data: Dict[str, Any], youtube_url: str) -> str:
        """Build complete HTML content"""

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{tutorial_data["title"]}</title>
    <style>
        {HTMLGenerator._get_styles()}
    </style>
</head>
<body>
    <button class="theme-toggle" onclick="toggleTheme()">🌓 Toggle Theme</button>
    
    <div class="header">
        <h1>{tutorial_data["title"]}</h1>
        <a href="{youtube_url}" class="video-link" target="_blank">🎥 Watch Original Video</a>
    </div>
    
    <div class="intro">
        <h2>📖 Introduction</h2>
        <p>{tutorial_data["introduction"]}</p>
    </div>
"""

        # Add steps
        for step in tutorial_data["steps"]:
            html += HTMLGenerator._build_step_html(step, youtube_url)

        html += f"""
    <script>
        {HTMLGenerator._get_javascript()}
    </script>
</body>
</html>
"""

        return html

    @staticmethod
    def _build_step_html(step: Dict[str, Any], youtube_url: str) -> str:
        """Build HTML for a single step"""
        # Get relative path from output/tutorial.html to frames folder
        # tutorial.html is in output/, frames are in ../frames/
        frame_path = Path(step["frame"])
        relative_img_path = f"../frames/{frame_path.name}"

        # Handle timestamp - could be float (seconds) or string (HH:MM:SS)
        timestamp = step["timestamp"]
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
        else:
            timestamp_seconds = timestamp

        return f"""
    <div class="step">
        <div class="step-header">
            <div class="step-number">{step["step_number"]}</div>
            <h2 class="step-title">{step["title"]}</h2>
        </div>
        <div class="step-explanation">
            {step["explanation"]}
        </div>
        <img src="{relative_img_path}" alt="Step {step["step_number"]}" class="step-image" onerror="this.style.display='none'">
        <div class="timestamp">
            ⏱️ Timestamp: {timestamp_seconds:.2f}s 
            <a href="{youtube_url}&t={int(timestamp_seconds)}s" target="_blank">Jump to video</a>
        </div>
    </div>
"""

    @staticmethod
    def _get_styles() -> str:
        """Get CSS styles"""
        return (
            HTMLGenerator._get_base_styles()
            + HTMLGenerator._get_theme_styles()
            + HTMLGenerator._get_layout_styles()
        )

    @staticmethod
    def _get_base_styles() -> str:
        """Get base CSS variables and reset"""
        return """
        :root {
            --bg-color: #f5f5f5;
            --card-bg: white;
            --text-color: #333;
            --text-secondary: #555;
            --shadow: rgba(0,0,0,0.1);
            --timestamp-bg: #f0f0f0;
            --timestamp-color: #666;
        }
        * { transition: background-color 0.3s ease, color 0.3s ease; }
        """

    @staticmethod
    def _get_theme_styles() -> str:
        """Get theme-specific styles"""
        return """
        [data-theme="dark"] {
            --bg-color: #1a1a1a;
            --card-bg: #2d2d2d;
            --text-color: #e0e0e0;
            --text-secondary: #b0b0b0;
            --shadow: rgba(0,0,0,0.3);
            --timestamp-bg: #3d3d3d;
            --timestamp-color: #a0a0a0;
        }
        """

    @staticmethod
    def _get_layout_styles() -> str:
        """Get layout and component styles"""
        return """
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 900px;
            margin: 0 auto;
            padding: 40px 20px;
            background-color: var(--bg-color);
            line-height: 1.6;
            color: var(--text-color);
        }
        .theme-toggle {
            position: fixed; top: 20px; right: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white; border: none; padding: 12px 20px;
            border-radius: 25px; cursor: pointer; font-weight: bold;
            box-shadow: 0 4px 6px var(--shadow); z-index: 1000;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white; padding: 40px; border-radius: 10px;
            margin-bottom: 30px; box-shadow: 0 4px 6px var(--shadow);
        }
        .step {
            background: var(--card-bg); padding: 30px;
            border-radius: 10px; margin-bottom: 30px;
            box-shadow: 0 2px 4px var(--shadow);
        }
        .step-number {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white; width: 50px; height: 50px; border-radius: 50%;
            display: flex; align-items: center; justify-content: center;
            font-size: 1.5em; font-weight: bold; margin-right: 20px;
        }
        .step-image { width: 100%; border-radius: 8px; margin-top: 20px; }
        .timestamp {
            background: var(--timestamp-bg); padding: 5px 15px;
            border-radius: 20px; color: var(--timestamp-color); margin-top: 10px;
        }
        """

    @staticmethod
    def _get_javascript() -> str:
        """Get JavaScript code"""
        return """
        const currentTheme = localStorage.getItem('theme') || 'light';
        document.documentElement.setAttribute('data-theme', currentTheme);
        
        function toggleTheme() {
            const theme = document.documentElement.getAttribute('data-theme');
            const newTheme = theme === 'light' ? 'dark' : 'light';
            document.documentElement.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);
        }
"""
