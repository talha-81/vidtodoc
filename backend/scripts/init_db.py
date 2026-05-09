import os
import sys
import logging
import subprocess
from sqlalchemy import text
from tenacity import retry, stop_after_attempt, wait_fixed

# Add parent directory to path to import core modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.database import SessionLocal

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@retry(stop=stop_after_attempt(5), wait=wait_fixed(2))
def check_db_connection():
    """Verify database connection is available."""
    try:
        logger.info("Checking database connection...")
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        logger.info("Database connection successful.")
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        raise e


def run_migrations():
    """Run Alembic migrations to update schema."""
    try:
        logger.info("Running database migrations...")
        # Run alembic upgrade head using subprocess to ensure clean context
        subprocess.run(
            [sys.executable, "-m", "alembic", "upgrade", "head"],
            check=True,
            cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        )
        logger.info("Database migrations completed successfully.")
    except subprocess.CalledProcessError as e:
        logger.error(f"Migration failed: {e}")
        sys.exit(1)


def main():
    """Main initialization routine."""
    logger.info("Starting database initialization...")

    # 1. Wait for DB to be ready
    check_db_connection()

    # 2. Run Migrations
    run_migrations()

    # 3. (Optional) Seed initial data check
    # Future: Add check for admin user and seed if missing

    logger.info("Database initialization completed successfully.")


if __name__ == "__main__":
    main()
