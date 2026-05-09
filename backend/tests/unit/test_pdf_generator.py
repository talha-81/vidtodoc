import pytest
from unittest.mock import patch, mock_open
from services.pdf_generator import PDFGenerator


@pytest.fixture
def mock_pdfkit():
    with patch("services.pdf_generator.pdfkit") as mock:
        yield mock


@pytest.fixture
def mock_logger():
    with patch("services.pdf_generator.logger") as mock:
        yield mock


@pytest.fixture
def sample_data():
    return {
        "title": "Test Tutorial",
        "introduction": "Intro Text",
        "youtube_url": "http://yt.com/video",
        "steps": [
            {
                "step_number": 1,
                "title": "Step 1",
                "explanation": "Do this.",
                "frame": "/tmp/img1.jpg",
                "timestamp": 10.5,
            }
        ],
    }


def test_generate_pdf(mock_pdfkit, mock_logger, sample_data, tmp_path):
    """Test PDF generation flow"""
    # Setup
    job_dir = tmp_path / "job_123"
    job_dir.mkdir()
    (job_dir / "output").mkdir()

    # Mock image opening
    with patch("builtins.open", mock_open(read_data=b"fake_image_data")):
        with patch("pathlib.Path.exists", return_value=True):
            result = PDFGenerator.generate(sample_data, job_dir)

    # Verify
    assert result == job_dir / "output" / "tutorial.pdf"
    mock_pdfkit.from_string.assert_called_once()

    # Check HTML content passed to pdfkit
    args, _ = mock_pdfkit.from_string.call_args
    html_content = args[0]
    assert "Test Tutorial" in html_content
    assert "Step 1" in html_content
    assert "data:image/jpeg;base64" in html_content  # Image embedded


def test_generate_pdf_no_image(mock_pdfkit, sample_data, tmp_path):
    """Test generation when image is missing"""
    job_dir = tmp_path / "job_123"
    job_dir.mkdir()
    (job_dir / "output").mkdir()

    with patch("pathlib.Path.exists", return_value=False):
        PDFGenerator.generate(sample_data, job_dir)

    args, _ = mock_pdfkit.from_string.call_args
    html_content = args[0]
    assert "Image not available" in html_content


def test_wkhtmltopdf_config_windows():
    """Test Windows configuration detection"""
    with patch("platform.system", return_value="Windows"):
        with patch("os.path.exists", return_value=True):
            with patch("services.pdf_generator.pdfkit.configuration") as mock_conf:
                config = PDFGenerator._get_wkhtmltopdf_config()
                assert config is not None
                mock_conf.assert_called_once()


def test_wkhtmltopdf_config_linux():
    """Test Linux configuration (None)"""
    with patch("platform.system", return_value="Linux"):
        config = PDFGenerator._get_wkhtmltopdf_config()
        assert config is None


def test_generate_error(mock_pdfkit, sample_data, tmp_path):
    """Test error handling"""
    mock_pdfkit.from_string.side_effect = Exception("PDF Error")
    job_dir = tmp_path / "job_error"
    job_dir.mkdir()
    (job_dir / "output").mkdir()

    with pytest.raises(Exception) as exc:
        PDFGenerator.generate(sample_data, job_dir)
    assert "PDF generation failed" in str(exc.value)
