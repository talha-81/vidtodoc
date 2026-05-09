"""Test resend verification endpoint"""

import urllib.request
import json

# Test with username
username = "Talha_81"
url = "http://127.0.0.1:8000/api/auth/resend-verification"
data = {"email": username}  # The schema field is named 'email' but accepts username too

print(f"Testing resend for: {username}")

req = urllib.request.Request(
    url,
    data=json.dumps(data).encode("utf-8"),
    headers={"Content-Type": "application/json"},
)

try:
    with urllib.request.urlopen(req) as response:
        print("SUCCESS!")
        print("Status Code:", response.getcode())
        print("Response:", response.read().decode("utf-8"))
        print("\nCheck the backend terminal for the verification link!")
except urllib.error.HTTPError as e:
    print(f"FAILED with status code: {e.code}")
    error_body = e.read().decode("utf-8")
    print("Error details:", error_body)
except Exception as e:
    print(f"Error: {e}")
