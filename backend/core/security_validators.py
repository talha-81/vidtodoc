"""
Security validation utilities for input sanitization and validation
"""

import re
from uuid import UUID
from fastapi import HTTPException, status


# Regex patterns for validation
YOUTUBE_URL_PATTERN = re.compile(
    r"^(https?://)?(www\.)?(youtube\.com/(watch\?v=|embed/|v/)|youtu\.be/)[\w-]{11}([&?].*)?$"
)
USERNAME_PATTERN = re.compile(r"^[a-zA-Z0-9_-]{3,100}$")
EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")

# Password requirements
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128

# Input size limits
MAX_USERNAME_LENGTH = 100
MAX_EMAIL_LENGTH = 255
MAX_URL_LENGTH = 2048
MAX_SEARCH_QUERY_LENGTH = 200


def validate_youtube_url(url: str) -> str:
    """
    Validate and sanitize YouTube URL.

    Args:
        url: YouTube URL to validate

    Returns:
        Validated URL string

    Raises:
        HTTPException: If URL is invalid or too long
    """
    if not url or not isinstance(url, str):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="YouTube URL is required"
        )

    # Check length
    if len(url) > MAX_URL_LENGTH:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"URL too long (max {MAX_URL_LENGTH} characters)",
        )

    # Validate format
    if not YOUTUBE_URL_PATTERN.match(url):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid YouTube URL format"
        )

    return url.strip()


def validate_username(username: str) -> str:
    """
    Validate and sanitize username.

    Args:
        username: Username to validate

    Returns:
        Validated username string

    Raises:
        HTTPException: If username is invalid
    """
    if not username or not isinstance(username, str):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Username is required"
        )

    username = username.strip()

    if len(username) < 3:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username must be at least 3 characters",
        )

    if len(username) > MAX_USERNAME_LENGTH:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Username too long (max {MAX_USERNAME_LENGTH} characters)",
        )

    if not USERNAME_PATTERN.match(username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username can only contain letters, numbers, hyphens, and underscores",
        )

    return username


def validate_email(email: str) -> str:
    """
    Validate and sanitize email address.

    Args:
        email: Email address to validate

    Returns:
        Validated email string (lowercase)

    Raises:
        HTTPException: If email is invalid
    """
    if not email or not isinstance(email, str):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Email is required"
        )

    email = email.strip().lower()

    if len(email) > MAX_EMAIL_LENGTH:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Email too long (max {MAX_EMAIL_LENGTH} characters)",
        )

    if not EMAIL_PATTERN.match(email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid email format"
        )

    return email


def validate_password(password: str) -> str:
    """
    Validate password strength.

    Args:
        password: Password to validate

    Returns:
        Validated password string

    Raises:
        HTTPException: If password doesn't meet requirements
    """
    if not password or not isinstance(password, str):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Password is required"
        )

    if len(password) < MIN_PASSWORD_LENGTH:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Password must be at least {MIN_PASSWORD_LENGTH} characters",
        )

    if len(password) > MAX_PASSWORD_LENGTH:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Password too long (max {MAX_PASSWORD_LENGTH} characters)",
        )

    # Check for at least one letter and one number (basic strength requirement)
    has_letter = any(c.isalpha() for c in password)
    has_number = any(c.isdigit() for c in password)

    if not (has_letter and has_number):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must contain at least one letter and one number",
        )

    return password


def sanitize_search_query(query: str) -> str:
    """
    Sanitize search query to prevent SQL injection in ILIKE patterns.

    Args:
        query: Search query string

    Returns:
        Sanitized query string with SQL special chars escaped
    """
    if not query:
        return ""

    # Limit length to prevent DoS
    query = query[:MAX_SEARCH_QUERY_LENGTH]

    # Escape SQL LIKE special characters: %, _, \
    # These can be used in pattern injection attacks
    query = query.replace("\\", "\\\\")  # Escape backslash first
    query = query.replace("%", "\\%")  # Escape percent
    query = query.replace("_", "\\_")  # Escape underscore

    return query.strip()


def validate_uuid(uuid_str: str, param_name: str = "id") -> UUID:
    """
    Validate UUID string format.

    Args:
        uuid_str: UUID string to validate
        param_name: Name of the parameter (for error messages)

    Returns:
        UUID object

    Raises:
        HTTPException: If UUID is invalid
    """
    try:
        return UUID(uuid_str)
    except (ValueError, AttributeError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid {param_name} format (must be a valid UUID)",
        )


def validate_pagination(page: int, size: int, max_size: int = 50) -> tuple[int, int]:
    """
    Validate and sanitize pagination parameters.

    Args:
        page: Page number
        size: Page size
        max_size: Maximum allowed page size

    Returns:
        Tuple of (validated_page, validated_size)
    """
    # Ensure page is at least 1
    page = max(1, page)

    # Clamp size between 1 and max_size
    size = max(1, min(size, max_size))

    return page, size


def validate_tier(tier: str) -> str:
    """
    Validate user tier value.

    Args:
        tier: Tier string to validate

    Returns:
        Validated tier string

    Raises:
        HTTPException: If tier is invalid
    """
    valid_tiers = ["free", "pro"]

    if tier not in valid_tiers:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid tier. Must be one of: {', '.join(valid_tiers)}",
        )

    return tier


def validate_sort_order(sort: str) -> str:
    """
    Validate sort order parameter.

    Args:
        sort: Sort order string

    Returns:
        Validated sort order ('asc' or 'desc')
    """
    valid_orders = ["asc", "desc"]

    if sort.lower() not in valid_orders:
        return "desc"  # Default to desc if invalid

    return sort.lower()
