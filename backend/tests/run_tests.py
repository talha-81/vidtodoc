import sys
import subprocess
import argparse
from pathlib import Path


def run_tests():
    parser = argparse.ArgumentParser(description="Run backend tests")
    parser.add_argument(
        "--type",
        choices=["all", "unit", "integration"],
        default="all",
        help="Type of tests to run",
    )
    parser.add_argument("--cov", action="store_true", help="Enable coverage reporting")
    parser.add_argument(
        "--html", action="store_true", help="Generate HTML coverage report"
    )

    args = parser.parse_args()

    # Get backend directory (parent of the tests directory)
    current_dir = Path(__file__).parent.resolve()
    backend_dir = current_dir.parent.resolve()

    # Change working directory to backend
    import os

    os.chdir(backend_dir)
    print(f"Working directory: {os.getcwd()}")

    # Use sys.executable -m pytest to ensure we use the correct environment
    cmd = [sys.executable, "-m", "pytest", "-c", "tests/pytest.ini"]

    if args.type != "all":
        target = Path("tests") / args.type
        cmd.append(str(target))
    else:
        # If running all, and pytest.ini defines testpaths, we might not need to append paths
        pass

    if args.cov:
        cmd.extend(["--cov=backend", "--cov-report=term-missing"])
        if args.html:
            cmd.append("--cov-report=html")

    print(f"Running command: {' '.join(cmd)}")

    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError:
        sys.exit(1)


if __name__ == "__main__":
    run_tests()
