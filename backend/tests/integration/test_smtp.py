import smtplib
import os
from dotenv import load_dotenv

# Load env vars
load_dotenv()

user = os.getenv("MAIL_USERNAME")
password = os.getenv("MAIL_PASSWORD")
server_host = os.getenv("MAIL_SERVER", "smtp-relay.brevo.com")
port = int(os.getenv("MAIL_PORT", "587"))

print("=" * 60)
print("Testing SMTP Configuration")
print(f"Server: {server_host}:{port}")
print(f"User:   {user}")
print(f"Pass:   {password[:4]}... (hidden)")
print("=" * 60)

try:
    print(f"1. Connecting to {server_host}:{port}...")
    server = smtplib.SMTP(server_host, port)

    print("2. Starting TLS...")
    server.starttls()

    print("3. Logging in...")
    server.login(user, password)

    print("✅ SUCCESS: SMTP Login Verified!")
    server.quit()
except Exception as e:
    print(f"❌ FAIL: {e}")
    print("\nTroubleshooting Tips:")
    if "535" in str(e):
        print("  - Error 535 means INVALID USERNAME or PASSWORD.")
        print("  - For Brevo: Username must be your login email.")
        print("  - For Brevo: Password must be your SMTP KEY (not login password).")
    elif "Timeout" in str(e):
        print(
            "  - Connection timed out. Check if Port 587 is blocked by your firewall/ISP."
        )
