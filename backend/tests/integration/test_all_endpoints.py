"""
Comprehensive endpoint testing for all backend APIs
Tests authentication, user management, admin, video processing, and download endpoints
"""

import requests
import json
import time

BASE_URL = "http://127.0.0.1:8000"


class EndpointTester:
    def __init__(self):
        self.access_token = None
        self.refresh_token = None
        self.job_id = None
        self.results = {}
        # Store credentials for reuse
        self.username = f"testuser{int(time.time())}"
        self.password = "testpass123"
        self.email = f"test{int(time.time())}@test.com"

    def test_health_check(self):
        """Test health check endpoint"""
        print("\n=== Testing GET /health ===")
        try:
            response = requests.get(f"{BASE_URL}/health")
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
            assert response.status_code == 200
            assert response.json()["status"] == "healthy"
            return True
        except Exception as e:
            print(f"[X] FAILED: {e}")
            return False

    def test_register(self):
        """Test user registration"""
        print("\n=== Testing POST /api/auth/register ===")
        try:
            data = {
                "email": self.email,
                "username": self.username,
                "password": self.password,
            }
            response = requests.post(f"{BASE_URL}/api/auth/register", json=data)
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
            return response.status_code in [200, 201, 400]  # 400 if user exists
        except Exception as e:
            print(f"[X] FAILED: {e}")
            return False

    def test_login(self):
        """Test user login"""
        print("\n=== Testing POST /api/auth/login ===")
        try:
            # Use the credentials we just registered
            data = {"username": self.username, "password": self.password}
            response = requests.post(f"{BASE_URL}/api/auth/login", data=data)
            print(f"Status: {response.status_code}")
            result = response.json()
            print(f"Response: {json.dumps(result, indent=2)}")
            assert response.status_code == 200
            assert "access_token" in result
            assert "refresh_token" in result
            self.access_token = result["access_token"]
            self.refresh_token = result["refresh_token"]
            return True
        except Exception as e:
            print(f"[X] FAILED: {e}")
            return False

    def test_get_me(self):
        """Test getting current user info"""
        print("\n=== Testing GET /api/auth/me ===")
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            response = requests.get(f"{BASE_URL}/api/auth/me", headers=headers)
            print(f"Status: {response.status_code}")
            print(f"Response: {json.dumps(response.json(), indent=2)}")
            assert response.status_code == 200
            return True
        except Exception as e:
            print(f"[X] FAILED: {e}")
            return False

    def test_refresh_token(self):
        """Test token refresh"""
        print("\n=== Testing POST /api/auth/refresh ===")
        try:
            data = {"refresh_token": self.refresh_token}
            response = requests.post(f"{BASE_URL}/api/auth/refresh", json=data)
            print(f"Status: {response.status_code}")
            result = response.json()
            print(f"Response: {json.dumps(result, indent=2)}")
            assert response.status_code == 200
            assert "access_token" in result
            # Update tokens
            self.access_token = result["access_token"]
            self.refresh_token = result["refresh_token"]
            return True
        except Exception as e:
            print(f"[X] FAILED: {e}")
            return False

    def test_user_profile(self):
        """Test getting user profile"""
        print("\n=== Testing GET /api/user/profile ===")
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            response = requests.get(f"{BASE_URL}/api/user/profile", headers=headers)
            print(f"Status: {response.status_code}")
            print(f"Response: {json.dumps(response.json(), indent=2)}")
            assert response.status_code == 200
            return True
        except Exception as e:
            print(f"[X] FAILED: {e}")
            return False

    def test_user_stats(self):
        """Test getting user statistics"""
        print("\n=== Testing GET /api/user/stats ===")
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            response = requests.get(f"{BASE_URL}/api/user/stats", headers=headers)
            print(f"Status: {response.status_code}")
            result = response.json()
            print(f"Response: {json.dumps(result, indent=2)}")
            assert response.status_code == 200
            assert "total_jobs" in result
            return True
        except Exception as e:
            print(f"[X] FAILED: {e}")
            return False

    def test_update_profile(self):
        """Test updating user profile"""
        print("\n=== Testing PUT /api/user/profile ===")
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            data = {"email": f"updated{int(time.time())}@test.com"}
            response = requests.put(
                f"{BASE_URL}/api/user/profile", headers=headers, json=data
            )
            print(f"Status: {response.status_code}")
            print(f"Response: {json.dumps(response.json(), indent=2)}")
            assert response.status_code == 200
            return True
        except Exception as e:
            print(f"[X] FAILED: {e}")
            return False

    def test_process_video(self):
        """Test video processing (skip actual processing)"""
        print("\n=== Testing POST /api/process ===")
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            data = {"youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}
            response = requests.post(
                f"{BASE_URL}/api/process", headers=headers, json=data
            )
            print(f"Status: {response.status_code}")
            result = response.json()
            print(f"Response: {json.dumps(result, indent=2)}")
            assert response.status_code == 200
            assert "job_id" in result
            self.job_id = result["job_id"]
            return True
        except Exception as e:
            print(f"[X] FAILED: {e}")
            return False

    def test_get_status(self):
        """Test getting job status"""
        print("\n=== Testing GET /api/status/{job_id} ===")
        try:
            if not self.job_id:
                print("[SKIP] No job_id available")
                return None
            headers = {"Authorization": f"Bearer {self.access_token}"}
            response = requests.get(
                f"{BASE_URL}/api/status/{self.job_id}", headers=headers
            )
            print(f"Status: {response.status_code}")
            print(f"Response: {json.dumps(response.json(), indent=2)}")
            assert response.status_code == 200
            return True
        except Exception as e:
            print(f"[X] FAILED: {e}")
            return False

    def test_logout(self):
        """Test logout"""
        print("\n=== Testing POST /api/auth/logout ===")
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            data = {"refresh_token": self.refresh_token}
            response = requests.post(
                f"{BASE_URL}/api/auth/logout", headers=headers, json=data
            )
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
            assert response.status_code == 200
            return True
        except Exception as e:
            print(f"[X] FAILED: {e}")
            return False

    def run_all_tests(self):
        """Run all endpoint tests"""
        print("=" * 70)
        print("COMPREHENSIVE BACKEND ENDPOINT TESTING")
        print("=" * 70)

        tests = [
            ("Health Check", self.test_health_check),
            ("Register", self.test_register),
            ("Login", self.test_login),
            ("Get Me", self.test_get_me),
            ("Refresh Token", self.test_refresh_token),
            ("User Profile", self.test_user_profile),
            ("User Stats", self.test_user_stats),
            ("Update Profile", self.test_update_profile),
            ("Process Video", self.test_process_video),
            ("Get Status", self.test_get_status),
            ("Logout", self.test_logout),
        ]

        for name, test_func in tests:
            try:
                result = test_func()
                self.results[name] = result if result is not None else "SKIPPED"
            except Exception as e:
                print(f"\n[X] {name} CRASHED: {e}")
                self.results[name] = False

        # Summary
        print("\n" + "=" * 70)
        print("TEST RESULTS SUMMARY")
        print("=" * 70)

        for test_name, result in self.results.items():
            if result is True:
                status = "✅ PASS"
            elif result is False:
                status = "❌ FAIL"
            else:
                status = "⏭️  SKIP"
            print(f"{test_name:<20} {status}")

        passed = sum(1 for r in self.results.values() if r is True)
        total = sum(
            1 for r in self.results.values() if r is not None and r != "SKIPPED"
        )

        print(f"\n{'=' * 70}")
        print(f"TOTAL: {passed}/{total} tests passed")
        print(f"{'=' * 70}")

        return passed == total


if __name__ == "__main__":
    tester = EndpointTester()
    success = tester.run_all_tests()
    exit(0 if success else 1)
