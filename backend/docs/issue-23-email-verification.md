# Issue #23: Email Verification & Password Recovery

## Overview

This document details the implementation of **secure email verification** and **password recovery** for the Vid2Doc platform. These features are critical for ensuring user identity, preventing spam accounts, and providing a secure mechanism for account recovery.

## Features

1. **Email Verification**:
    - Users are created with `is_email_verified=False`.
    - A secure, random verification token is generated upon registration.
    - An HTML email is sent via **Brevo (Sendinblue) SMTP**.
    - Verification links expire in **24 hours**.

2. **Password Recovery**:
    - "Forgot Password" flow triggers a secure reset link.
    - Reset tokens expire in **1 hour**.
    - Single-use tokens prevent replay attacks.
    - Password updates automatically invalidate session tokens (refresh tokens).

3. **Security**:
    - **Cryptographically Secure Tokens**: Used `secrets` module for high-entropy generation.
    - **Rate Limiting**: Protected `resend-verification`, `forgot-password`, and `reset-password` endpoints.
    - **Background Cleanup**: Automated daily job removes expired tokens.
    - **HTTPS Enforcement**: Verification links typically use HTTPS (configured via `ALLOWED_ORIGINS`).

## Architecture

### Database Models

- **`User`**: Added `is_email_verified` (bool) and `email_verified_at` (datetime).
- **`EmailVerificationToken`**: Stores `token`, `user_id`, `expires_at`, `is_used` (24h expiry).
- **`PasswordResetToken`**: Stores `token`, `user_id`, `expires_at`, `is_used` (1h expiry).

### Services

- **`backend/services/email.py`**: Handles SMTP connection and HTML template rendering using `fastapi-mail`.
- **`backend/services/token_cleanup.py`**: Scheduled task to delete expired tokens.

## API Reference

### 1. Register

- **POST** `/api/auth/register`
- **Behavior**: Creates user, generates token, sends verification email.

### 2. Verify Email

- **POST** `/api/auth/verify-email`
- **Body**: `{ "token": "..." }`
- **Behavior**: Validates token, marks user as verified.

### 3. Resend Verification

- **POST** `/api/auth/resend-verification`
- **Body**: `{ "email": "..." }`
- **Rate Limit**: 20/minute (Anonymous)

### 4. Forgot Password

- **POST** `/api/auth/forgot-password`
- **Body**: `{ "email": "..." }`
- **Behavior**: Sends reset link if account exists. Always returns 200 OK to prevent user enumeration.

### 5. Reset Password

- **POST** `/api/auth/reset-password`
- **Body**: `{ "token": "...", "new_password": "..." }`
- **Behavior**: Updates password, revokes all refresh tokens.

## Configuration

Required environment variables in `.env`:

```bash
# Email Configuration (Brevo/Sendinblue)
MAIL_USERNAME=your_brevo_email@example.com
MAIL_PASSWORD=your_smtp_key
MAIL_FROM=no-reply@vid2doc.com
MAIL_PORT=587
MAIL_SERVER=smtp-relay.brevo.com
MAIL_FROM_NAME=Vid2Doc
MAIL_STARTTLS=True
MAIL_STARTTLS=True
MAIL_SSL_TLS=False
```

### Domain Verification (Brevo)

To ensure high deliverability:

1. **SPF Record**: Add `v=spf1 include:spf.sendinblue.com mx ~all` to your domain's DNS.
2. **DKIM Record**: Add the `mail._domainkey` selector provided by Brevo.
3. **DMARC**: Configure `_dmarc` TXT record for strict policy enforcement.

## Testing

### Automated Tests

Run the integration test suite:

```bash
pytest tests/integration/test_email_verification.py -v
```

### Manual Verification

1. Register a user via Swagger UI.
2. Check email inbox for verification link.
3. Click link or use `/verify-email` endpoint.
4. Verify DB state: `SELECT is_email_verified FROM users;`.
