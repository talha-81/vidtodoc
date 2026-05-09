import pytest
from unittest.mock import patch, AsyncMock
from models import User, EmailVerificationToken, PasswordResetToken


@pytest.fixture
def mock_send_email():
    with patch("services.email.FastMail.send_message", new_callable=AsyncMock) as mock:
        yield mock


def test_register_triggers_verification_email(client, test_db, mock_send_email):
    # Register new user
    response = client.post(
        "/api/auth/register",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "strongpassword123",
            "tier": "free",
        },
    )
    assert response.status_code == 201

    # Check DB for user and token
    user = test_db.query(User).filter(User.email == "test@example.com").first()
    assert user is not None
    assert user.is_email_verified is False

    token = (
        test_db.query(EmailVerificationToken)
        .filter(EmailVerificationToken.user_id == user.id)
        .first()
    )
    assert token is not None
    assert token.is_used is False

    # Verify email was sent (background task)
    # Note: FastApi TestClient runs background tasks synchronously by default
    assert mock_send_email.called
    assert mock_send_email.call_count == 1


def test_verify_email_success(client, test_db, mock_send_email):
    # Setup: Register user
    client.post(
        "/api/auth/register",
        json={
            "email": "verify@example.com",
            "username": "verifyuser",
            "password": "strongpassword123",
        },
    )
    user = test_db.query(User).filter(User.email == "verify@example.com").first()
    token = (
        test_db.query(EmailVerificationToken)
        .filter(EmailVerificationToken.user_id == user.id)
        .first()
    )

    # Verify
    response = client.post("/api/auth/verify-email", json={"token": token.token})
    assert response.status_code == 200
    assert response.json()["message"] == "Email verified successfully"

    # Check DB
    test_db.refresh(user)
    test_db.refresh(token)
    assert user.is_email_verified is True
    assert token.is_used is True


def test_verify_email_invalid_token(client, test_db):
    response = client.post(
        "/api/auth/verify-email", json={"token": "invalid_token_123"}
    )
    assert response.status_code == 400
    assert "Invalid or expired" in response.json()["detail"]


def test_resend_verification(client, test_db, mock_send_email):
    # Setup: Register user
    client.post(
        "/api/auth/register",
        json={
            "email": "resend@example.com",
            "username": "resenduser",
            "password": "strongpassword123",
        },
    )
    mock_send_email.reset_mock()  # Reset count from registration

    # Resend
    response = client.post(
        "/api/auth/resend-verification", json={"email": "resend@example.com"}
    )
    assert response.status_code == 200

    # Verify new token created
    user = test_db.query(User).filter(User.email == "resend@example.com").first()
    tokens = (
        test_db.query(EmailVerificationToken)
        .filter(EmailVerificationToken.user_id == user.id)
        .all()
    )
    assert len(tokens) == 2  # 1 from register, 1 from resend
    assert mock_send_email.called


def test_forgot_password_and_reset(client, test_db, mock_send_email):
    # Setup: Register user
    client.post(
        "/api/auth/register",
        json={
            "email": "reset@example.com",
            "username": "resetuser",
            "password": "oldpassword123",
        },
    )

    # Forgot Password
    response = client.post(
        "/api/auth/forgot-password", json={"email": "reset@example.com"}
    )
    assert response.status_code == 200
    assert "reset instructions sent" in response.json()["message"]

    # Get token
    user = test_db.query(User).filter(User.email == "reset@example.com").first()
    token = (
        test_db.query(PasswordResetToken)
        .filter(PasswordResetToken.user_id == user.id)
        .first()
    )
    assert token is not None

    # Reset Password
    response = client.post(
        "/api/auth/reset-password",
        json={"token": token.token, "new_password": "newstrongpassword456"},
    )
    assert response.status_code == 200
    assert "Password reset successfully" in response.json()["message"]

    # Verify login with new password
    login_response = client.post(
        "/api/auth/login",
        data={"username": "resetuser", "password": "newstrongpassword456"},
    )
    assert login_response.status_code == 200
    assert "access_token" in login_response.json()
