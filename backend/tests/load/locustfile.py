from locust import task, between
from common import AuthenticatedUser


class StandardUser(AuthenticatedUser):
    """Simulates a regular user browsing the platform."""

    weight = 80
    wait_time = between(2, 5)

    @task(3)
    def view_dashboard(self):
        """Fetch user profile and statistics."""
        if self.token:
            self.client.get("/api/user/profile", headers=self.headers)
            self.client.get("/api/user/stats", headers=self.headers)

    @task(2)
    def browse_history(self):
        """View processing history."""
        if self.token:
            self.client.get("/api/user/history?page=1&size=10", headers=self.headers)

    @task(1)
    def view_settings(self):
        """Simulate viewing settings/quota."""
        if self.token:
            self.client.get("/api/user/analytics", headers=self.headers)


class CreatorUser(AuthenticatedUser):
    """Simulates a user actively creating content."""

    weight = 15
    wait_time = between(5, 15)  # Slower pace due to processing times

    @task
    def process_video_lifecycle(self):
        """Simulate the full flow of processing a video (shortcircuited for load test cost)."""
        if not self.token:
            return

        # 1. Submit a job (Using a known safe reliable URL, or a mock if available)
        # Note: In a real load test, we might want to mock the actual AI processing to save costs.
        # For now, we will hit the endpoint but expect rate limits or queues.
        payload = {
            "youtube_url": "https://www.youtube.com/watch?v=jNQXAC9IVRw"
        }  # Me at the zoo (short)
        response = self.client.post("/api/process", json=payload, headers=self.headers)

        if response.status_code == 200:
            job_id = response.json().get("job_id")

            # 2. Check status a few times
            for _ in range(3):
                self.client.get(f"/api/status/{job_id}", headers=self.headers)


class AdminUser(AuthenticatedUser):
    """Simulates an admin monitoring the system."""

    weight = 5
    wait_time = between(5, 10)

    def on_start(self):
        """Register as admin (mock - requires existing admin creds normally)."""
        # For load testing, we might just assume standard auth works
        # unless we specifically seed an admin account.
        # For safety/simplicity in this automated script, we'll treat them as high-privilege read users
        # or just fallback to standard auth if admin seeding isn't part of this script.
        super().on_start()
        # Ideally, we would upgrade this user to admin directly in DB,
        # but that's hard from outside. We will test public admin endpoints if any,
        # or skipping actual admin restricted ones if we can't easily make them admin.

        # NOTE: Without a seeded admin, these will likely fail with 403.
        # We will keep them to verify the 403 response performance too (it still hits DB).

    @task
    def check_system_health(self):
        if self.token:
            self.client.get("/api/admin/metrics", headers=self.headers)
            self.client.get("/api/admin/users", headers=self.headers)
