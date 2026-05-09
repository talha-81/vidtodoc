import concurrent.futures
import time
import random
from sqlalchemy.orm import Session
from core.database import SessionLocal
from models import Tutorial, Job, JobStatus
import logging

# Configure logging
import os

# Configure logging
log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "results")
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, "load_test.txt")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler(log_file), logging.StreamHandler()],
)
logger = logging.getLogger(__name__)

NUM_USERS = 50
REQUESTS_PER_USER = 20


def simulate_user_activity(user_id):
    """Simulates a user performing DB operations"""
    db: Session = SessionLocal()
    try:
        start_time = time.time()
        for i in range(REQUESTS_PER_USER):
            # 1. Read tutorials (simulating browsing)
            tutorials = (
                db.query(Tutorial).order_by(Tutorial.created_at.desc()).limit(10).all()
            )
            _ = len(tutorials)

            # 2. Simulate random status check (simulating polling)
            pending_jobs = db.query(Job).filter(Job.status == JobStatus.PENDING).count()
            _ = pending_jobs

            # Slight delay to simulate think time
            time.sleep(random.uniform(0.01, 0.05))

        duration = time.time() - start_time
        return duration
    except Exception as e:
        logger.error(f"User {user_id} failed: {e}")
        return None
    finally:
        db.close()


def run_load_test():
    logger.info(
        f"Starting load test with {NUM_USERS} concurrent users, {REQUESTS_PER_USER} requests each."
    )

    start_total = time.time()

    with concurrent.futures.ThreadPoolExecutor(max_workers=NUM_USERS) as executor:
        futures = [executor.submit(simulate_user_activity, i) for i in range(NUM_USERS)]
        results = [f.result() for f in concurrent.futures.as_completed(futures)]

    end_total = time.time()
    total_duration = end_total - start_total

    successful_users = [r for r in results if r is not None]
    avg_duration = (
        sum(successful_users) / len(successful_users) if successful_users else 0
    )

    logger.info(f"Load test completed in {total_duration:.2f}s")
    logger.info(f"Average duration per user session: {avg_duration:.2f}s")
    logger.info(f"Total requests: {NUM_USERS * REQUESTS_PER_USER}")
    logger.info(
        f"Requests per second (approx): {(NUM_USERS * REQUESTS_PER_USER) / total_duration:.2f}"
    )


if __name__ == "__main__":
    run_load_test()
