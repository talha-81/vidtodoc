"""Test registration to see the actual error message"""

import urllib.request
import json
import urllib.error

# Test with a unique email
import random
import string


def random_string(length=5):
    return "".join(random.choices(string.ascii_letters + string.digits, k=length))


username = f"TestUser{random_string()}"
email = f"testuser{random_string()}@example.com"
password = "TestPass123"

url = "http://127.0.0.1:8000/api/auth/register"
data = {"username": username, "email": email, "password": password, "tier": "free"}

print(f"Attempting to register: {username} / {email}")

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
except urllib.error.HTTPError as e:
    print(f"FAILED with status code: {e.code}")
    error_body = e.read().decode("utf-8")
    print("Error details:", error_body)
    try:
        error_json = json.loads(error_body)
        print(f"Error message: {error_json.get('detail', 'No detail provided')}")
    except Exception:
        pass
