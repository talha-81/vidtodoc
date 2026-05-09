import random
import string
from locust import HttpUser, between


def random_string(length=10):
    """Generate a random alphanumeric string."""
    return "".join(random.choices(string.ascii_letters + string.digits, k=length))


def random_email():
    """Generate a random email address."""
    return f"loadtest_{random_string(8)}@example.com"


class AuthenticatedUser(HttpUser):
    """Base class for users that need authentication."""

    abstract = True
    wait_time = between(1, 4)

    def on_start(self):
        """Register and login a new user on start."""
        self.username = f"user_{random_string(8)}"
        self.password = "LoadTestPass123"
        self.email = random_email()

        # Register
        self.client.post(
            "/api/auth/register",
            json={
                "email": self.email,
                "username": self.username,
                "password": self.password,
            },
        )

        # Login to get token
        response = self.client.post(
            "/api/auth/login",
            data={"username": self.username, "password": self.password},
        )

        if response.status_code == 200:
            self.token = response.json()["access_token"]
            self.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            self.token = None
            self.headers = {}

    def get_auth_header(self):
        """Get Authorization header."""
        return self.headers
