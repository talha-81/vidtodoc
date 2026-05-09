"""
Tests for html_generator.py
"""

from pathlib import Path  # noqa: F401

from services.html_generator import HTMLGenerator


class TestHTMLGenerator:
    """Test suite for HTMLGenerator"""

    def test_generate_happy_path(self, sample_tutorial_data, temp_job_dir):
        """Test successful HTML generation"""
        output_path = temp_job_dir / "output" / "tutorial.html"
        output_path.parent.mkdir(exist_ok=True)

        result_path = HTMLGenerator.generate(
            sample_tutorial_data, "https://youtube.com/watch?v=test", output_path
        )

        assert result_path.exists()
        assert result_path == output_path

        # Read and verify content
        with open(result_path, "r", encoding="utf-8") as f:
            html_content = f.read()

        assert sample_tutorial_data["title"] in html_content
        assert sample_tutorial_data["introduction"] in html_content
        for step in sample_tutorial_data["steps"]:
            assert step["title"] in html_content

    def test_generate_empty_steps(self, temp_job_dir):
        """Test HTML generation with no steps"""
        tutorial_data = {
            "title": "Empty Tutorial",
            "introduction": "No steps",
            "steps": [],
        }

        output_path = temp_job_dir / "output" / "tutorial.html"
        output_path.parent.mkdir(exist_ok=True)

        result_path = HTMLGenerator.generate(
            tutorial_data, "https://youtube.com/watch?v=test", output_path
        )

        assert result_path.exists()
        with open(result_path, "r", encoding="utf-8") as f:
            html_content = f.read()

        assert "Empty Tutorial" in html_content
        assert "No steps" in html_content

    def test_build_html(self, sample_tutorial_data):
        """Test HTML building"""
        html = HTMLGenerator._build_html(
            sample_tutorial_data, "https://youtube.com/watch?v=test"
        )

        assert "<!DOCTYPE html>" in html
        assert sample_tutorial_data["title"] in html
        assert sample_tutorial_data["introduction"] in html

    def test_build_step_html(self, sample_tutorial_data):
        """Test individual step HTML building"""
        step = sample_tutorial_data["steps"][0]
        step_html = HTMLGenerator._build_step_html(
            step, "https://youtube.com/watch?v=test"
        )

        assert step["title"] in step_html
        assert step["explanation"] in step_html
        assert str(step["step_number"]) in step_html

    def test_get_styles(self):
        """Test CSS styles generation"""
        styles = HTMLGenerator._get_styles()

        assert "body" in styles
        assert "font-family" in styles
        assert len(styles) > 100  # Should be substantial CSS

    def test_get_javascript(self):
        """Test JavaScript generation"""
        js = HTMLGenerator._get_javascript()

        assert "toggleTheme" in js
        assert "localStorage" in js
        assert "data-theme" in js

    def test_build_html_with_youtube_link(self):
        """Test HTML building includes YouTube link"""
        tutorial_data = {
            "title": "Test Tutorial",
            "introduction": "Test intro",
            "steps": [],
        }

        youtube_url = "https://youtube.com/watch?v=xyz789"
        html = HTMLGenerator._build_html(tutorial_data, youtube_url)

        assert youtube_url in html
        assert "Watch Original Video" in html

    def test_styles_include_theme_support(self):
        """Test that styles include dark theme support"""
        styles = HTMLGenerator._get_styles()

        assert '[data-theme="dark"]' in styles
        assert "--bg-color" in styles
        assert "--card-bg" in styles
