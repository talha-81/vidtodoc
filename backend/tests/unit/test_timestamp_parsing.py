from unittest.mock import MagicMock, patch
from services.tutorial_processor import TutorialProcessor


class TestTimestampParsing:
    """Tests for timestamp parsing logic in TutorialProcessor"""

    def test_parse_hh_mm_ss(self):
        """Test parsing HH:MM:SS string"""
        # We can test the logic by mocking the repository call
        # or by inspecting the method code.
        # Since extraction to utility wasn't done, we'll instantiate and call the method.

        mock_db = MagicMock()
        processor = TutorialProcessor(
            "http://url", "00000000-0000-0000-0000-000000000000", mock_db
        )

        # Data with HH:MM:SS
        data = {
            "title": "Test",
            "steps": [
                {
                    "step_number": 1,
                    "title": "Step 1",
                    "explanation": "Desc",
                    "timestamp_seconds": "01:30:15",  # 1h 30m 15s = 3600 + 1800 + 15 = 5415
                    "timestamp": "01:30:15",
                }
            ],
        }

        # Mock create_tutorial to return a mock object
        mock_tutorial = MagicMock()
        mock_tutorial.id = "tut_id"
        with patch(
            "repositories.TutorialRepository.create_tutorial",
            return_value=mock_tutorial,
        ):
            with patch(
                "repositories.TutorialRepository.create_tutorial_steps"
            ) as mock_create_steps:
                processor._save_tutorial_to_database(data, "path/to/html")

                # Check call args
                args = mock_create_steps.call_args
                steps_data = args[0][2]  # 3rd arg is steps_data

                assert steps_data[0]["timestamp_seconds"] == 5415.0

    def test_parse_mm_ss(self):
        """Test parsing MM:SS string"""
        mock_db = MagicMock()
        processor = TutorialProcessor(
            "http://url", "00000000-0000-0000-0000-000000000000", mock_db
        )

        data = {
            "title": "Test",
            "steps": [
                {
                    "step_number": 1,
                    "title": "Step 1",
                    "explanation": "Desc",
                    "timestamp_seconds": "05:30",  # 5m 30s = 330
                    "timestamp": "05:30",
                }
            ],
        }

        mock_tutorial = MagicMock()
        mock_tutorial.id = "tut_id"
        with patch(
            "repositories.TutorialRepository.create_tutorial",
            return_value=mock_tutorial,
        ):
            with patch(
                "repositories.TutorialRepository.create_tutorial_steps"
            ) as mock_create_steps:
                processor._save_tutorial_to_database(data, "path")
                steps_data = mock_create_steps.call_args[0][2]
                assert steps_data[0]["timestamp_seconds"] == 330.0

    def test_parse_float_string(self):
        """Test parsing float in string format"""
        mock_db = MagicMock()
        processor = TutorialProcessor(
            "url", "00000000-0000-0000-0000-000000000000", mock_db
        )

        data = {
            "title": "Test",
            "steps": [
                {
                    "step_number": 1,
                    "title": "S1",
                    "explanation": "D",
                    "timestamp_seconds": "120.5",
                    "timestamp": 120.5,
                }
            ],
        }

        mock_tutorial = MagicMock()
        mock_tutorial.id = "tut_id"
        with patch(
            "repositories.TutorialRepository.create_tutorial",
            return_value=mock_tutorial,
        ):
            with patch(
                "repositories.TutorialRepository.create_tutorial_steps"
            ) as mock_create_steps:
                processor._save_tutorial_to_database(data, "path")
                steps_data = mock_create_steps.call_args[0][2]
                assert steps_data[0]["timestamp_seconds"] == 120.5

    def test_fallback_to_zero(self):
        """Test fallback for invalid format"""
        mock_db = MagicMock()
        processor = TutorialProcessor(
            "url", "00000000-0000-0000-0000-000000000000", mock_db
        )

        data = {
            "title": "Test",
            "steps": [
                {
                    "step_number": 1,
                    "title": "S1",
                    "explanation": "D",
                    "timestamp_seconds": "invalid_time",
                    "timestamp": "invalid",
                }
            ],
        }

        mock_tutorial = MagicMock()
        mock_tutorial.id = "tut_id"
        with patch(
            "repositories.TutorialRepository.create_tutorial",
            return_value=mock_tutorial,
        ):
            with patch(
                "repositories.TutorialRepository.create_tutorial_steps"
            ) as mock_create_steps:
                processor._save_tutorial_to_database(data, "path")
                steps_data = mock_create_steps.call_args[0][2]
                assert steps_data[0]["timestamp_seconds"] == 0.0
