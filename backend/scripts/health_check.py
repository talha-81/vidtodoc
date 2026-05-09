import sys
import os
import requests
import logging
import time

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def check_health(url, retries=3, delay=2):
    """
    Check the health of the API endpoint.
    """
    for attempt in range(retries):
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                logger.info(
                    f"Health check passed for {url}. Status: {response.status_code}"
                )
                return True
            else:
                logger.warning(
                    f"Health check received non-200 status: {response.status_code}"
                )
        except requests.exceptions.RequestException as e:
            logger.warning(f"Attempt {attempt + 1}/{retries} failed: {e}")
            if attempt < retries - 1:
                time.sleep(delay)

    logger.error(f"Health check failed for {url} after {retries} attempts.")
    return False


if __name__ == "__main__":
    # Default URL, can be overridden by env var
    API_URL = os.getenv("API_URL", "http://localhost:8000/health")

    # If using API prefix, adjust accordingly.
    # Example: http://localhost:8000/api/health

    if check_health(API_URL):
        sys.exit(0)
    else:
        sys.exit(1)
