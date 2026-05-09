"""
Authentication endpoints for user registration and login
"""

from datetime import timedelta, datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Request, status, Form
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from api.deps import get_db, get_current_active_user, oauth2_scheme
from fastapi import BackgroundTasks
from core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_access_token,
    generate_jti,
    is_token_blacklisted,
    blacklist_token,
    create_random_token,
)
from core.security_validators import (
    validate_email,
    validate_username,
    validate_password,
)
from core.config import settings
from models.user import User
from models.refresh_token import RefreshToken
from models.email_verification import EmailVerificationToken
from models.password_reset import PasswordResetToken

from models.schemas import (
    UserCreate,
    UserResponse,
    TokenResponse,
    RefreshTokenRequest,
    VerificationRequest,
    EmailRequest,
    PasswordResetConfirm,
    SetUsernameRequest,
    OnboardingRequest,
    VerifyEmailResponse,
)
from services.email import send_verification_email, send_password_reset_email
from services.user_service import UserService
from middleware.rate_limit import limiter  # noqa: F401
import logging

router = APIRouter(prefix="/auth")


@router.post(
    "/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
@limiter.limit(settings.RATE_LIMIT_ANON)
async def register(
    request: Request,
    user_data: UserCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    Register a new user.
    """
    # Validate input fields
    try:
        validated_email = validate_email(user_data.email)
        # Username will be set after email verification
        validated_username = None

        validated_password = validate_password(user_data.password)
    except HTTPException as e:
        logging.error(f"Validation failed for registration: {e.detail}")
        raise

    # Check if user already exists (by email only)
    existing_user = db.query(User).filter(User.email == validated_email).first()

    if existing_user:
        if existing_user.email == validated_email:
            # Check if the account is verified
            if existing_user.is_email_verified:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered. Please login.",
                )

            # User exists but is not verified: Update password and resend verification
            hashed_password = get_password_hash(validated_password)
            existing_user.hashed_password = hashed_password
            # Username remains NULL until user sets it after verification

            try:
                db.commit()
                db.refresh(existing_user)

                # Invalidate old tokens
                db.query(EmailVerificationToken).filter(
                    EmailVerificationToken.user_id == existing_user.id
                ).update({EmailVerificationToken.is_used: True})

                # Generate new verification token
                token = create_random_token()
                expires_at = datetime.utcnow() + timedelta(hours=24)

                verification_token = EmailVerificationToken(
                    token=token, user_id=existing_user.id, expires_at=expires_at
                )
                db.add(verification_token)
                db.commit()

                # Send verification email in background
                background_tasks.add_task(
                    send_verification_email,
                    email=existing_user.email,
                    token=token,
                    username=existing_user.username,
                )

                return existing_user

            except IntegrityError:
                db.rollback()
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="User update failed",
                )

    # Create new user with validated inputs
    hashed_password = get_password_hash(validated_password)
    new_user = User(
        email=validated_email,
        username=validated_username,
        hashed_password=hashed_password,
        tier=user_data.tier,
        is_email_verified=False,  # Explicitly set to False
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        # Generate verification token
        token = create_random_token()
        expires_at = datetime.utcnow() + timedelta(hours=24)

        verification_token = EmailVerificationToken(
            token=token, user_id=new_user.id, expires_at=expires_at
        )
        db.add(verification_token)
        db.commit()

        # Send verification email in background
        background_tasks.add_task(
            send_verification_email,
            email=new_user.email,
            token=token,
            username=new_user.username,
        )

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User registration failed",
        )

    return new_user


@router.post("/login", response_model=TokenResponse)
@limiter.limit(settings.RATE_LIMIT_ANON)
async def login(
    request: Request,
    background_tasks: BackgroundTasks,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
    remember_me: Optional[bool] = Form(None),
):
    """
    Login endpoint (OAuth2 compatible).

    Args:
        request: FastAPI request object (required for rate limiting)
        background_tasks: Background tasks for sending emails
        form_data: OAuth2 form with username and password
        db: Database session
        remember_me: Optional flag to stay logged in for 30 days

    Returns:
        JWT access token and refresh token

    Raises:
        HTTPException: If credentials are invalid
    """
    # Find user by username OR email (for convenience)
    user = (
        db.query(User)
        .filter(
            (User.username == form_data.username) | (User.email == form_data.username)
        )
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not registered",
            headers={"WWW-Authenticate": "Bearer", "X-Error-Type": "user_not_found"},
        )

    if not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect password",
            headers={
                "WWW-Authenticate": "Bearer",
                "X-Error-Type": "invalid_credentials",
            },
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user"
        )

    # Check if email is verified
    if not user.is_email_verified:
        # Invalidate old unused tokens
        db.query(EmailVerificationToken).filter(
            EmailVerificationToken.user_id == user.id,
            EmailVerificationToken.is_used.is_(False),
        ).update({EmailVerificationToken.is_used: True})

        # Generate new verification token
        token = create_random_token()
        expires_at = datetime.utcnow() + timedelta(hours=24)

        verification_token = EmailVerificationToken(
            token=token, user_id=user.id, expires_at=expires_at
        )
        db.add(verification_token)
        db.commit()

        # Send verification email in background
        background_tasks.add_task(
            send_verification_email,
            email=user.email,
            token=token,
            username=user.username,
        )

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Verify your account. A new verification email has been sent to your email.",
        )

    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    # Use email as subject if username is not yet set
    token_subject = user.username if user.username else user.email

    access_token = create_access_token(
        data={"sub": token_subject, "tier": user.tier},
        expires_delta=access_token_expires,
    )

    # Generate JTI and create refresh token
    jti = generate_jti()

    # Calculate refresh token expiration
    if remember_me:
        refresh_expires_delta = timedelta(days=30)
    else:
        refresh_expires_delta = timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

    refresh_token_str = create_refresh_token(
        data={"sub": token_subject, "remember": True if remember_me else False},
        jti=jti,
        expires_delta=refresh_expires_delta,
    )

    # Store refresh token in database
    refresh_token_expires = datetime.utcnow() + refresh_expires_delta
    refresh_token_db = RefreshToken(
        token_jti=jti,
        user_id=user.id,
        expires_at=refresh_token_expires,
    )
    db.add(refresh_token_db)
    db.commit()

    # Check for custom AI settings to determine unlimited status
    is_unlimited = UserService.is_user_unlimited(db, user.id)

    # Create response object and set is_unlimited
    user_response = UserResponse.model_validate(user)
    user_response.is_unlimited = is_unlimited

    return {
        "access_token": access_token,
        "refresh_token": refresh_token_str,
        "token_type": "bearer",
        "needs_username": user.username is None,
        "needs_onboarding": not user.onboarding_completed,
        "user": user_response,
    }


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """
    Get current user information.

    Args:
        current_user: Current authenticated user
        db: Database session

    Returns:
        Current user data
    """
    # Check for custom AI settings to determine unlimited status
    is_unlimited = UserService.is_user_unlimited(db, current_user.id)

    # Create response object and set is_unlimited
    response = UserResponse.model_validate(current_user)
    response.is_unlimited = is_unlimited
    return response


@router.post("/logout")
async def logout(
    refresh_request: RefreshTokenRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """
    Logout user by blacklisting their refresh token.

    Args:
        refresh_request: Request containing refresh token to revoke
        current_user: Current authenticated user
        db: Database session

    Returns:
        Success message

    Raises:
        HTTPException: If refresh token is invalid
    """
    # Decode refresh token
    payload = decode_access_token(refresh_request.refresh_token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )

    # Get JTI from token
    jti = payload.get("jti")
    if jti is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token - missing JTI",
        )

    # Get token expiration
    exp = payload.get("exp")
    if exp is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token - missing expiration",
        )

    expires_at = datetime.fromtimestamp(exp)

    # Blacklist the token
    blacklist_token(jti, expires_at, db)

    # Also revoke in refresh_tokens table
    token_db = db.query(RefreshToken).filter(RefreshToken.token_jti == jti).first()
    if token_db:
        token_db.is_revoked = True
        db.commit()

    return {"message": "Successfully logged out"}


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    refresh_request: RefreshTokenRequest, db: Session = Depends(get_db)
):
    """
    Refresh access token using refresh token with token rotation.

    Args:
        refresh_request: Request containing refresh token
        db: Database session

    Returns:
        New access token and refresh token

    Raises:
        HTTPException: If refresh token is invalid, revoked, or blacklisted
    """
    # Decode refresh token
    payload = decode_access_token(refresh_request.refresh_token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Verify token type
    if payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Get JTI from token
    jti = payload.get("jti")
    if jti is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token - missing JTI",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Check if token is blacklisted
    if is_token_blacklisted(jti, db):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has been revoked",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Get token from database
    token_db = db.query(RefreshToken).filter(RefreshToken.token_jti == jti).first()

    if token_db is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Check if token is revoked or expired
    if not token_db.is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token is invalid or expired",
            headers={"WWW-Authenticate": "Bearer"},
        )

    username: str = payload.get("sub")
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Get user from database - check both username and email
    user = (
        db.query(User)
        .filter((User.username == username) | (User.email == username))
        .first()
    )
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Revoke old refresh token (token rotation)
    token_db.is_revoked = True
    db.commit()

    # Create new tokens
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    new_access_token = create_access_token(
        data={"sub": user.username, "tier": user.tier},
        expires_delta=access_token_expires,
    )

    # Generate new JTI and create new refresh token
    new_jti = generate_jti()
    # Calculate refresh token expiration
    is_remember = payload.get("remember", False)
    if is_remember:
        refresh_expires_delta = timedelta(days=30)
    else:
        refresh_expires_delta = timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

    new_refresh_token_str = create_refresh_token(
        data={"sub": user.username, "remember": is_remember},
        jti=new_jti,
        expires_delta=refresh_expires_delta,
    )

    # Store new refresh token in database
    refresh_token_expires = datetime.utcnow() + refresh_expires_delta
    new_refresh_token_db = RefreshToken(
        token_jti=new_jti,
        user_id=user.id,
        expires_at=refresh_token_expires,
    )
    db.add(new_refresh_token_db)
    db.commit()

    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token_str,
        "token_type": "bearer",
    }


@router.post("/verify-email", response_model=VerifyEmailResponse)
@limiter.limit(settings.RATE_LIMIT_ANON)
async def verify_email(
    request: Request, verification: VerificationRequest, db: Session = Depends(get_db)
):
    """
    Verify user email address using token.
    Returns access token and onboarding status to direct user flow.
    """
    token = verification.token
    token_db = (
        db.query(EmailVerificationToken)
        .filter(EmailVerificationToken.token == token)
        .first()
    )

    if not token_db or not token_db.is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired verification token",
        )

    user = token_db.user
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    if user.is_email_verified:
        # Already verified - check if onboarding is complete
        if user.username and user.onboarding_completed:
            return VerifyEmailResponse(
                message="Email already verified",
                needs_username=False,
                needs_onboarding=False,
            )

    # Mark token as used and verify user
    token_db.is_used = True
    user.is_email_verified = True
    user.email_verified_at = datetime.utcnow()
    db.commit()

    # Create temporary access token for onboarding flow
    access_token_expires = timedelta(hours=1)  # Temporary token for onboarding
    access_token = create_access_token(
        data={"sub": user.email, "tier": user.tier},  # Use email since username is NULL
        expires_delta=access_token_expires,
    )

    return VerifyEmailResponse(
        message="Email verified successfully",
        access_token=access_token,
        needs_username=user.username is None,
        needs_onboarding=not user.onboarding_completed,
    )


@router.post("/set-username")
async def set_username(
    username_data: SetUsernameRequest,
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
):
    """
    Set username after email verification.
    Uses temporary token from email verification.
    """
    # Decode token (contains email during onboarding, use email instead)
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

    email_or_username = payload.get("sub")
    if not email_or_username:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        )

    # Find user by email or username (for onboarding it's email)
    user = (
        db.query(User)
        .filter(
            (User.email == email_or_username) | (User.username == email_or_username)
        )
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if not user.is_email_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Email must be verified first",
        )

    if user.username is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already set",
        )

    # Validate username
    validated_username = validate_username(username_data.username)

    # Check if username is already taken
    existing_user = db.query(User).filter(User.username == validated_username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken",
        )

    # Set username
    user.username = validated_username
    db.commit()
    db.refresh(user)

    # Create new token with username (for future requests)
    access_token_expires = timedelta(hours=1)
    new_access_token = create_access_token(
        data={"sub": user.username, "tier": user.tier},
        expires_delta=access_token_expires,
    )

    return {
        "message": "Username set successfully",
        "access_token": new_access_token,
    }


@router.get("/check-username")
async def check_username(username: str, db: Session = Depends(get_db)):
    """
    Check if a username is available.
    """
    if not username or len(username) < 3:
        return {"available": False, "message": "Username too short"}

    try:
        validated_username = validate_username(username)
    except HTTPException:
        return {"available": False, "message": "Invalid username format"}

    existing_user = db.query(User).filter(User.username == validated_username).first()
    if existing_user:
        return {"available": False, "message": "Username already taken"}

    return {"available": True, "message": "Username available"}


@router.post("/complete-onboarding")
async def complete_onboarding(
    onboarding_data: OnboardingRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """
    Complete onboarding questionnaire.
    Stores user preferences and marks onboarding as complete.
    """
    if current_user.onboarding_completed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Onboarding already completed",
        )

    # Update user with onboarding data
    current_user.primary_use_case = onboarding_data.primary_use_case
    current_user.video_types = onboarding_data.video_types
    current_user.user_role = onboarding_data.user_role
    current_user.onboarding_completed = True

    db.commit()
    db.refresh(current_user)

    # Create final access token and refresh token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": current_user.username, "tier": current_user.tier},
        expires_delta=access_token_expires,
    )

    # Generate refresh token
    jti = generate_jti()
    refresh_token_str = create_refresh_token(
        data={"sub": current_user.username}, jti=jti
    )

    # Store refresh token in database
    refresh_token_expires = datetime.utcnow() + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )
    refresh_token_db = RefreshToken(
        token_jti=jti,
        user_id=current_user.id,
        expires_at=refresh_token_expires,
    )
    db.add(refresh_token_db)
    db.commit()

    return {
        "message": "Onboarding completed successfully",
        "access_token": access_token,
        "refresh_token": refresh_token_str,
        "token_type": "bearer",
    }


@router.post("/resend-verification")
@limiter.limit(settings.RATE_LIMIT_ANON)
async def resend_verification(
    request: Request,
    email_req: EmailRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    Resend email verification link.
    Accepts email OR username for convenience.
    """
    # Try to find user by email OR username
    user = (
        db.query(User)
        .filter((User.email == email_req.email) | (User.username == email_req.email))
        .first()
    )

    # Security: Don't reveal if user exists or not
    if not user:
        # Return success to prevent enumeration
        return {"message": "If account exists, verification email sent."}

    if user.is_email_verified:
        return {"message": "Email already verified"}

    # Invalidate old unused tokens
    old_tokens = (
        db.query(EmailVerificationToken)
        .filter(
            EmailVerificationToken.user_id == user.id,
            EmailVerificationToken.is_used.is_(False),
        )
        .all()
    )
    for t in old_tokens:
        t.is_used = True

    # Generate new token
    token = create_random_token()
    expires_at = datetime.utcnow() + timedelta(hours=24)

    new_token = EmailVerificationToken(
        token=token, user_id=user.id, expires_at=expires_at
    )
    db.add(new_token)
    db.commit()

    # Send email
    background_tasks.add_task(
        send_verification_email, email=user.email, token=token, username=user.username
    )

    return {"message": "If account exists, verification email sent."}


@router.post("/forgot-password")
@limiter.limit(settings.RATE_LIMIT_ANON)
async def forgot_password(
    request: Request,
    email_req: EmailRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    Request password reset link.
    """
    user = db.query(User).filter(User.email == email_req.email).first()

    if not user:
        return {"message": "If account exists, reset instructions sent."}

    # Invalidate old unused password tokens
    old_tokens = (
        db.query(PasswordResetToken)
        .filter(
            PasswordResetToken.user_id == user.id, PasswordResetToken.is_used.is_(False)
        )
        .all()
    )
    for t in old_tokens:
        t.is_used = True

    # Generate token (1 hour expiry)
    token = create_random_token()
    expires_at = datetime.utcnow() + timedelta(hours=1)

    reset_token = PasswordResetToken(
        token=token, user_id=user.id, expires_at=expires_at
    )
    db.add(reset_token)
    db.commit()

    # Send email
    background_tasks.add_task(
        send_password_reset_email, email=user.email, token=token, username=user.username
    )

    return {"message": "If account exists, reset instructions sent."}


@router.post("/reset-password")
@limiter.limit(settings.RATE_LIMIT_ANON)
async def reset_password(
    request: Request, reset_data: PasswordResetConfirm, db: Session = Depends(get_db)
):
    """
    Reset password using token.
    """
    token_db = (
        db.query(PasswordResetToken)
        .filter(PasswordResetToken.token == reset_data.token)
        .first()
    )

    if not token_db or not token_db.is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token",
        )

    user = token_db.user
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    # Validate new password strength
    validate_password(reset_data.new_password)

    # Update password
    user.hashed_password = get_password_hash(reset_data.new_password)

    # Mark token used
    token_db.is_used = True

    # Security: Revoke all active refresh tokens for this user
    # to force re-login on all devices
    db.query(RefreshToken).filter(RefreshToken.user_id == user.id).update(
        {RefreshToken.is_revoked: True}
    )

    db.commit()

    return {"message": "Password reset successfully"}
