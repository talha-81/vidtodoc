#!/usr/bin/env python3
"""
Database test execution script
Run this to verify database tests pass before PR submission
"""

import sys
import os
import subprocess

# Add backend to path and set working directory
TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.dirname(TESTS_DIR)

# Switch to backend directory so relative paths in test suite list work
os.chdir(BACKEND_DIR)

# Add backend to path to allow imports
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)


class Logger(object):
    """Logger that writes to both stdout and a file"""

    def __init__(self, filename):
        self.terminal = sys.stdout
        self.log = open(filename, "w", encoding="utf-8")

    def write(self, message):
        self.terminal.write(message)
        self.log.write(message)

    def flush(self):
        # this flush method is needed for python 3 compatibility.
        # this handles the flush command by doing nothing.
        # you might want to specify some extra behavior here.
        self.terminal.flush()
        self.log.flush()


def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70 + "\n")


def run_command(cmd, description):
    """Run a command and return success status"""
    print(f"▶ {description}...")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)

    if result.returncode == 0:
        print(f"✓ {description} - PASSED")
        if result.stdout:
            print(result.stdout)
        return True
    else:
        print(f"✗ {description} - FAILED")
        if result.stderr:
            print("Error output:")
            print(result.stderr)
        if result.stdout:
            print("Standard output:")
            print(result.stdout)
        return False


def _get_test_db_url():
    """Get test database URL from environment"""
    # Use environment variable for test database URL
    db_url = os.getenv(
        "TEST_DATABASE_URL", "postgresql://postgres:zoro@localhost:5432/vid2doc_test"
    )
    return db_url


def _test_db_connection(engine):
    """Test database connection with a simple query"""
    from sqlalchemy import text

    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        result.fetchone()


def _print_db_setup_instructions():
    """Print database setup instructions"""
    print("\nTo fix:")
    print("1. Start PostgreSQL")
    print("2. Create test database:")
    print("   psql -U postgres")
    print("   CREATE DATABASE vid2doc_test;")
    print("   \\q")


def check_database_connection():
    """Verify database connection"""
    print_header("DATABASE CONNECTION CHECK")

    try:
        from sqlalchemy import create_engine

        test_db_url = _get_test_db_url()
        print(f"Testing connection to: {test_db_url}")

        engine = create_engine(test_db_url, echo=False)
        _test_db_connection(engine)

        print("✓ Database connection successful")
        engine.dispose()
        return True

    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        _print_db_setup_instructions()
        return False


def _check_model_imports():
    """Check model imports"""
    from models import Job, JobStatus, Tutorial, TutorialStep, User, UsageMetric  # noqa: F401

    print("✓ Models imported")


def _check_repository_imports():
    """Check repository imports"""
    from repositories import JobRepository, TutorialRepository  # noqa: F401

    print("✓ Repositories imported")


def check_imports():
    """Verify all imports work"""
    print_header("IMPORT CHECK")

    try:
        print("Importing models...")
        _check_model_imports()

        print("Importing repositories...")
        _check_repository_imports()

        return True

    except Exception as e:
        print(f"✗ Import failed: {e}")
        import traceback

        traceback.print_exc()
        return False


def run_test_suite(test_file, description):
    """Run a specific test file"""
    cmd = f"python -m pytest {test_file} -v --tb=short"
    return run_command(cmd, description)


def _get_database_test_suites():
    """Get list of database test suites"""
    return [
        ("tests/test_database_models.py", "Database Models Tests"),
        ("tests/test_database_repositories.py", "Repository Tests"),
        ("tests/test_database_integration.py", "Integration Tests"),
    ]


def _run_database_tests(results):
    """Run all database tests"""
    print_header("DATABASE TESTS")
    test_suites = _get_database_test_suites()

    for test_file, description in test_suites:
        results[test_file] = run_test_suite(test_file, description)


def _print_test_summary(results):
    """Print summary of test results"""
    print_header("TEST SUMMARY")

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    print(f"Total Checks: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    print()

    for name, status in results.items():
        status_icon = "✓" if status else "✗"
        print(f"{status_icon} {name}")

    print()
    return passed, total


def _print_final_result(passed, total):
    """Print final test result"""
    if passed == total:
        print("=" * 70)
        print("  🎉 ALL DATABASE TESTS PASSED! 🎉")
        print("  Ready for PR submission")
        print("=" * 70)
        return True
    else:
        print("=" * 70)
        print("  ❌ SOME TESTS FAILED")
        print("  Fix failures before submitting PR")
        print("=" * 70)
        return False


def main():
    """Main test execution"""
    # Setup logging to file
    sys.stdout = Logger("database_test_result.txt")

    print_header("DATABASE TEST SUITE")
    print("Backend Database Test Execution and Validation")

    results = {}

    # Step 1: Check imports
    results["imports"] = check_imports()
    if not results["imports"]:
        print("\n❌ Import check failed. Fix imports before running tests.")
        return False

    # Step 2: Check database
    results["database"] = check_database_connection()
    if not results["database"]:
        print("\n❌ Database check failed. Set up database before running tests.")
        return False

    # Step 3: Run database tests
    _run_database_tests(results)

    # Summary
    passed, total = _print_test_summary(results)
    return _print_final_result(passed, total)


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
