"""
Security utilities for password hashing and JWT token management
"""

import uuid
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from core.config import settings

# Password hashing context
# Note: bcrypt has a 72-byte password limit, passlib will handle truncation
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a hashed password.

    Args:
        plain_password: The plain text password
        hashed_password: The hashed password to compare against

    Returns:
        True if password matches, False otherwise
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    Hash a password using bcrypt.

    Passlib automatically handles bcrypt's 72-byte password limit.

    Args:
        password: Plain text password to hash

    Returns:
        Hashed password string
    """
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT access token.

    Args:
        data: Dictionary of claims to encode in the token
        expires_delta: Optional custom expiration time

    Returns:
        Encoded JWT token string
    """
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM
    )

    return encoded_jwt


def decode_access_token(token: str) -> Optional[dict]:
    """
    Decode and verify a JWT access token.

    Args:
        token: JWT token string to decode

    Returns:
        Decoded token payload if valid, None otherwise
    """
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        return None


def generate_jti() -> str:
    """
    Generate a unique JWT ID (JTI) for token tracking.

    Returns:
        Unique UUID string
    """
    return str(uuid.uuid4())


def create_refresh_token(
    data: dict, jti: str, expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create a JWT refresh token with longer expiration and unique JTI.

    Args:
        data: Dictionary of claims to encode in the token
        jti: Unique JWT ID for token tracking and rotation
        expires_delta: Optional custom expiration time

    Returns:
        Encoded JWT refresh token string
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

    to_encode.update({"exp": expire, "type": "refresh", "jti": jti})
    encoded_jwt = jwt.encode(
        to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def is_token_blacklisted(jti: str, db: Session) -> bool:
    """
    Check if a token JTI is in the blacklist.

    Args:
        jti: JWT ID to check
        db: Database session

    Returns:
        True if token is blacklisted, False otherwise
    """
    from models.token_blacklist import TokenBlacklist

    blacklisted = (
        db.query(TokenBlacklist).filter(TokenBlacklist.token_jti == jti).first()
    )

    return blacklisted is not None


def blacklist_token(jti: str, expires_at: datetime, db: Session) -> None:
    """
    Add a token to the blacklist.

    Args:
        jti: JWT ID to blacklist
        expires_at: When the token expires
        db: Database session
    """
    from models.token_blacklist import TokenBlacklist

    blacklist_entry = TokenBlacklist(
        token_jti=jti, blacklisted_at=datetime.utcnow(), expires_at=expires_at
    )
    db.add(blacklist_entry)
    db.commit()


def create_random_token() -> str:
    """
    Create a secure random token string (URL safe).
    """
    import secrets

    return secrets.token_urlsafe(32)
