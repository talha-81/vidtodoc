import sys
import os
from datetime import datetime, timezone

# Add parent directory to path to allow importing modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from core.database import SessionLocal
from core.security import get_password_hash
from models import User


def create_superuser():
    """
    Create a new superuser with verified email and active status.
    """
    db: Session = SessionLocal()
    try:
        print("--- Create Superuser ---")
        email = input("Email: ").strip()
        username = input("Username: ").strip()
        password = input("Password: ").strip()

        if not email or not username or not password:
            print("Error: All fields are required.")
            return

        # Check if user already exists
        existing_user = db.query(User).filter(User.email == email).first()
        if existing_user:
            print(f"Error: User with email {email} already exists.")
            return

        existing_username = db.query(User).filter(User.username == username).first()
        if existing_username:
            print(f"Error: User with username {username} already exists.")
            return

        # Create new superuser
        user = User(
            email=email,
            username=username,
            hashed_password=get_password_hash(password),
            full_name="Super Admin",
            is_active=True,
            is_superuser=True,
            is_email_verified=True,  # Pre-verified
            email_verified_at=datetime.now(timezone.utc),
            tier="pro",
            monthly_request_count=0,
            user_role="Admin",
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        print("\nSuccess! Superuser created:")
        print(f"ID: {user.id}")
        print(f"Email: {user.email}")
        print(f"Username: {user.username}")
        print(f"Verified: {user.is_email_verified}")
        print(f"Superuser: {user.is_superuser}")

    except Exception as e:
        print(f"An error occurred: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    create_superuser()
