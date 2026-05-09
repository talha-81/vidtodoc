"""
Background task scheduler for periodic jobs
"""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import logging

logger = logging.getLogger(__name__)

# Global scheduler instance
scheduler = BackgroundScheduler()


def start_scheduler():
    """
    Start the background scheduler for periodic tasks.
    """
    from services.token_cleanup import run_scheduled_cleanup

    # Schedule token cleanup to run daily at 3 AM
    scheduler.add_job(
        run_scheduled_cleanup,
        trigger=CronTrigger(hour=3, minute=0),
        id="token_cleanup",
        name="Clean up expired tokens",
        replace_existing=True,
    )

    if not scheduler.running:
        scheduler.start()
        logger.info("Background scheduler started")


def stop_scheduler():
    """
    Stop the background scheduler.
    """
    if scheduler.running:
        scheduler.shutdown()
        logger.info("Background scheduler stopped")
