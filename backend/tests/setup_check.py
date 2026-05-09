"""
Setup script for database tests
Run this before running pytest
"""

import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def check_imports():
    """Check that all imports work"""
    print("Checking imports...")
    try:
        from models import Job, JobStatus, Tutorial, TutorialStep, User, UsageMetric  # noqa: F401
        from repositories import JobRepository, TutorialRepository  # noqa: F401

        print("✓ All models and repositories import successfully")
        return True
    except Exception as e:
        print(f"✗ Import error: {e}")
        return False


def check_database_connection():
    """Check database connection"""
    print("\nChecking database connection...")
    try:
        from sqlalchemy import create_engine
        from core.database import Base

        # Try to connect to test database
        # Use environment variable for test database URL
        db_url = os.getenv(
            "TEST_DATABASE_URL",
            "postgresql://postgres:zoro@localhost:5432/vid2doc_test",
        )
        engine = create_engine(db_url, echo=False)

        # Try to create tables
        Base.metadata.create_all(engine)
        print("✓ Successfully connected to test database")
        print(f"  URL: {db_url}")

        # Clean up
        Base.metadata.drop_all(engine)
        engine.dispose()
        return True

    except Exception as e:
        print(f"✗ Database connection error: {e}")
        print("\nTo fix:")
        print("1. Make sure PostgreSQL is running")
        print("2. Create test database:")
        print("   psql -U postgres")
        print("   DROP DATABASE IF EXISTS vid2doc_test;")
        print("   CREATE DATABASE vid2doc_test;")
        print("   \\q")
        return False


def main():
    """Run all checks"""
    print("=" * 60)
    print("DATABASE TESTS SETUP CHECK")
    print("=" * 60)

    imports_ok = check_imports()
    db_ok = check_database_connection()

    print("\n" + "=" * 60)
    if imports_ok and db_ok:
        print("✓ ALL CHECKS PASSED - Ready to run tests!")
        print("=" * 60)
        print("\nRun tests with:")
        print("  python -m pytest tests/test_database_models.py -v")
        print("  python -m pytest tests/test_database_repositories.py -v")
        print("  python -m pytest tests/test_database_integration.py -v")
        print("\nOr all at once:")
        print("  python -m pytest tests/test_database_*.py -v")
        return 0
    else:
        print("✗ CHECKS FAILED - Fix errors above before running tests")
        print("=" * 60)
        return 1


if __name__ == "__main__":
    sys.exit(main())
