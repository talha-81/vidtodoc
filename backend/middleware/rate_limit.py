"""
Rate limiting configuration using SlowAPI
"""

from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address
from jose import jwt, JWTError
from core.config import settings


def get_user_tier_limit(request: Request) -> str:
    """
    Determine rate limit based on user tier from JWT token.
    Falls back to IP-based anonymous limit if no valid token.
    """
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return settings.RATE_LIMIT_ANON

    token = auth_header.split(" ")[1]
    try:
        # We only decode to get payload, we don't verify db existence here for performance
        # Verification happens in auth dependency
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        # Assuming 'tier' is in token payload (we might need to add it to token generation)
        # OR we just default to FREE if we can't check tier without DB lookup.
        # For MVP, let's assume all users are FREE unless we check DB (which is expensive for rate limit)
        # Optimization: Add 'tier' to JWT access token claims in auth.py

        tier = payload.get("tier", "free")
        if tier == "pro":
            return settings.RATE_LIMIT_PRO
        return settings.RATE_LIMIT_FREE

    except JWTError:
        return settings.RATE_LIMIT_ANON


def get_rate_limit_key(request: Request) -> str:
    """
    Rate limiting key: User ID if authenticated, IP if anonymous
    Crucially, we try to extract sub even from expired tokens to avoid
    punishing the IP address when a token just expired.
    """
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header.split(" ")[1]
        try:
            # We skip signature verification for rate limiting purposes
            # This allows us to identify the user even if the token is expired
            # The actual security check happens in the auth dependency
            payload = jwt.get_unverified_claims(token)
            return payload.get("sub") or get_remote_address(request)
        except JWTError:
            pass
    return get_remote_address(request)


# Initialize rate limiter with dynamic limit support
limiter = Limiter(
    key_func=get_rate_limit_key, default_limits=[settings.RATE_LIMIT_ANON]
)
