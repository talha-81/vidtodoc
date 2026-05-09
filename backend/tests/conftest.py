"""
Pytest fixtures for mocking external dependencies in tests
"""

import pytest
from unittest.mock import MagicMock, Mock  # noqa: F401
from unittest.mock import MagicMock, Mock  # noqa: F401, F811
import sys
import os

# Add backend to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


@pytest.fixture
def mock_openai_client():
    """Mock OpenAI client for AI service tests"""
    client = MagicMock()

    # Mock chat completion response
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[
        0
    ].message.content = '{"title": "Test Tutorial", "introduction": "Test intro", "steps": [{"step_number": 1, "title": "Step 1", "explanation": "Test explanation"}]}'
    mock_response.usage.completion_tokens = 50
    mock_response.usage.total_tokens = 100

    client.chat.completions.create.return_value = mock_response
    return client


@pytest.fixture
def mock_whisper_model():
    """Mock Whisper model for transcription tests"""
    model = MagicMock()

    # Mock transcribe response
    mock_result = {
        "segments": [
            {"start": 0.0, "end": 5.0, "text": "This is a test transcript."},
            {"start": 5.0, "end": 10.0, "text": "Second segment of transcript."},
        ],
        "text": "This is a test transcript. Second segment of transcript.",
    }

    model.transcribe.return_value = mock_result
    return model


@pytest.fixture
def mock_video_capture():
    """Mock cv2.VideoCapture for video processing tests"""
    capture = MagicMock()

    # Mock video properties
    capture.get.side_effect = lambda prop: {
        5: 30.0,  # FPS
        7: 300.0,  # Frame count (10 seconds at 30fps)
    }.get(prop, 0)

    # Mock frame reading
    capture.isOpened.return_value = True
    capture.read.return_value = (True, MagicMock())  # (success, frame)

    return capture


@pytest.fixture
def mock_yt_dlp():
    """Mock yt-dlp for video download tests"""
    mock_ydl = MagicMock()

    # Mock extract_info
    mock_ydl.extract_info.return_value = {
        "title": "Test Video",
        "duration": 120,
        "id": "test123",
    }

    return mock_ydl


@pytest.fixture
def mock_pdfkit():
    """Mock pdfkit for PDF generation tests"""
    mock_pdf = MagicMock()
    mock_pdf.from_string.return_value = None  # Successful generation
    mock_pdf.configuration.return_value = MagicMock()
    return mock_pdf


@pytest.fixture
def sample_tutorial_data():
    """Sample tutorial data for testing"""
    return {
        "title": "Test Tutorial",
        "introduction": "This is a test tutorial introduction.",
        "steps": [
            {
                "step_number": 1,
                "title": "First Step",
                "explanation": "This is the first step explanation.",
                "timestamp": 0.0,
                "frame": "/tmp/test/frames/frame_0.00.jpg",
            },
            {
                "step_number": 2,
                "title": "Second Step",
                "explanation": "This is the second step explanation.",
                "timestamp": 5.0,
                "frame": "/tmp/test/frames/frame_5.00.jpg",
            },
        ],
    }


@pytest.fixture
def sample_transcript():
    """Sample transcript for testing"""
    return "This is a sample video transcript. It contains multiple sentences. This helps test the tutorial structuring."


@pytest.fixture
def temp_job_dir(tmp_path):
    """Create a temporary job directory structure"""
    job_dir = tmp_path / "test_job"
    job_dir.mkdir()

    # Create subdirectories
    (job_dir / "frames").mkdir()
    (job_dir / "output").mkdir()

    return job_dir


# Database testing fixtures
@pytest.fixture(scope="function")
def test_db():
    """Create a test database session with PostgreSQL"""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from core.database import Base

    # Use environment variable for test database URL, fallback to local default
    SQLALCHEMY_DATABASE_URL = os.getenv(
        "TEST_DATABASE_URL", "postgresql://postgres:zoro@localhost:5432/vid2doc_test"
    )

    engine = create_engine(SQLALCHEMY_DATABASE_URL, echo=False)

    # Create all tables
    Base.metadata.create_all(engine)

    # Create session
    TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = TestSessionLocal()

    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
        # Clean up all data after test
        Base.metadata.drop_all(engine)
        engine.dispose()


@pytest.fixture
def sample_job_data():
    """Sample job data for testing"""
    return {
        "youtube_url": "https://www.youtube.com/watch?v=test123",
        "video_title": "Test Video Title",
        "status": "pending",
        "progress": 0,
        "message": "Job created",
    }


@pytest.fixture
def sample_tutorial_db_data():
    """Sample tutorial data for database testing"""
    return {
        "title": "Test Tutorial",
        "description": "Test tutorial description",
        "summary": "Test summary",
        "transcript": "This is a test transcript",
        "total_steps": 2,
        "html_path": "/tmp/test/tutorial.html",
    }


@pytest.fixture
def sample_step_data():
    """Sample tutorial step data"""
    return [
        {
            "step_number": 1,
            "timestamp": 0.0,
            "title": "First Step",
            "description": "First step description",
            "image_path": "/tmp/test/frames/frame_1.jpg",
        },
        {
            "step_number": 2,
            "timestamp": 10.5,
            "title": "Second Step",
            "description": "Second step description",
            "image_path": "/tmp/test/frames/frame_2.jpg",
        },
    ]


@pytest.fixture
def client(test_db):
    """Test client with database session override"""
    from main import app
    from core.database import get_db
    from fastapi.testclient import TestClient

    def override_get_db():
        try:
            yield test_db
        finally:
            pass  # test_db fixture handles closing

    app.dependency_overrides[get_db] = override_get_db

    # Disable rate limiting for tests
    app.state.limiter.enabled = False

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()
    # Re-enable rate limiting after tests
    app.state.limiter.enabled = True
