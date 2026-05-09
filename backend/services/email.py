import logging
from pathlib import Path

from datetime import datetime
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType
from core.config import settings

# Configure logging
logger = logging.getLogger(__name__)

# Configure FastMail
conf = ConnectionConfig(
    MAIL_USERNAME=settings.MAIL_USERNAME,
    MAIL_PASSWORD=settings.MAIL_PASSWORD,
    MAIL_FROM=settings.MAIL_FROM,
    MAIL_PORT=settings.MAIL_PORT,
    MAIL_SERVER=settings.MAIL_SERVER,
    MAIL_FROM_NAME=settings.MAIL_FROM_NAME,
    MAIL_STARTTLS=settings.MAIL_STARTTLS,
    MAIL_SSL_TLS=settings.MAIL_SSL_TLS,
    USE_CREDENTIALS=settings.USE_CREDENTIALS,
    VALIDATE_CERTS=settings.VALIDATE_CERTS,
    TEMPLATE_FOLDER=Path(__file__).parent.parent / "templates" / "email",
)


async def send_verification_email(email: str, token: str, username: str = ""):
    """
    Send email verification link to the user.
    For development: logs the verification link instead of sending email.
    """
    try:
        # Construct verification link
        base_url = (
            settings.cors_origins[0]
            if settings.cors_origins
            else "http://localhost:5173"
        )
        verification_link = f"{base_url}/verify-email?token={token}"

        # FOR DEVELOPMENT: Print verification link to console
        print("=" * 80)
        print("📧 VERIFICATION EMAIL (Development Mode)")
        print(f"To: {email}")
        print(f"Username: {username}")
        print(f"Verification Link: {verification_link}")
        print("=" * 80)

        # Production email sending
        if settings.MAIL_USERNAME and settings.MAIL_PASSWORD:
            message = MessageSchema(
                subject="Verify your Vid2Doc email",
                recipients=[email],
                template_body={
                    "link": verification_link,
                    "username": username,
                    "current_year": datetime.now().year,
                },
                subtype=MessageType.html,
            )
            fm = FastMail(conf)
            await fm.send_message(message, template_name="verification.html")
        else:
            logger.warning(
                "SMTP credentials not set. Email not sent. Check console for link."
            )

        logger.info(f"Verification email logged for {email}")

    except Exception as e:
        error_msg = str(e)
        logger.error(f"Failed to send verification email to {email}: {error_msg}")
        print(f"❌ Email sending failed: {error_msg}")

        if "535" in error_msg:
            print("💡 HINT: Authentication Failed (Error 535).")
            print("   - GMAIL: Use an 'App Password', not your login password.")
            print(
                "   - BREVO: Use your 'SMTP Key' (Master Password), not your login password."
            )
            print("     Get it here: https://app.brevo.com/settings/keys/smtp")

        print("👉 Use the link above to verify manually.")
        # Don't raise exception to avoid breaking the registration flow
        pass


async def send_password_reset_email(email: str, token: str, username: str):
    """
    Send password reset link to the user.
    For development: logs the reset link instead of sending email.
    """
    try:
        base_url = (
            settings.cors_origins[0]
            if settings.cors_origins
            else "http://localhost:5173"
        )
        reset_link = f"{base_url}/reset-password?token={token}"

        # FOR DEVELOPMENT: Print reset link to console
        print("=" * 80)
        print("🔒 PASSWORD RESET EMAIL (Development Mode)")
        print(f"To: {email}")
        print(f"Username: {username}")
        print(f"Reset Link: {reset_link}")
        print("=" * 80)

        # Production email sending
        if settings.MAIL_USERNAME and settings.MAIL_PASSWORD:
            message = MessageSchema(
                subject="Reset your Vid2Doc password",
                recipients=[email],
                template_body={
                    "link": reset_link,
                    "username": username,
                    "current_year": datetime.now().year,
                },
                subtype=MessageType.html,
            )
            fm = FastMail(conf)
            await fm.send_message(message, template_name="reset_password.html")
        else:
            logger.warning(
                "SMTP credentials not set. Email not sent. Check console for link."
            )

        logger.info(f"Password reset email logged for {email}")

    except Exception as e:
        logger.error(f"Failed to send password reset email to {email}: {str(e)}")
        print(f"❌ Email sending failed: {str(e)}")
        pass
