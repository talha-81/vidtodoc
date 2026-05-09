# Issue #13: Rate Limiting & User Quotas System

## Overview

This document details the implementation of the Rate Limiting and User Quota system designed to manage API resource usage and prevent abuse. The system introduces tier-based restrictions (Free vs. Pro) and request rate limits to ensure fair usage and system stability.

## Features

### 1. Rate Limiting

Request rate limiting is implemented using `slowapi` to prevent rapidfire API calls that could overwhelm the server.

- **Authentication Endpoints**: Protected against brute-force attacks.
  - `/api/register`: 3 requests per minute.
  - `/api/login`: 5 requests per minute.
- **Video Processing**:
  - `/api/process`: 5 requests per minute.

### 2. User Quotas (Tier-Based)

User quotas limit the number of specific high-cost operations (like video processing) a user can perform within a monthly cycle.

| Tier | Monthly Limit |
| :--- | :--- |
| **Free** | 5 requests |
| **Pro** | 100 requests |

### 3. Monthly Reset Logic

Usage counts are automatically reset on a monthly cycle using a **"Lazy Reset"** strategy.

- When a user makes a request, the system checks if 30 days have passed since their `last_quota_reset_date`.
- If 30+ days have passed, `monthly_request_count` is reset to 0, and the reset date is updated to the current time *before* processing the new request.

## Implementation Details

### Database Schema (`User` Model)

Three new columns were added to the `users` table:

- `tier` (String): User's subscription level (default: "free").
- `monthly_request_count` (Integer): Tracks consumption in the current cycle.
- `last_quota_reset_date` (DateTime): Timestamp of the last cycle reset.

### Dependencies

- **`check_quota`** (`backend/api/deps_quota.py`):
  - Handles the lazy reset logic.
  - Checks if the user has exceeded their tier's limit.
  - Raises `429 Too Many Requests` if the quota is exceeded.

### Rate Limiter

- **`limiter`** (`backend/middleware/rate_limit.py`):
  - Configured with `slowapi`.
  - Uses `get_remote_address` as the default key function.

## Configuration

Tier limits are defined in `backend/api/deps_quota.py`:

```python
TIER_LIMITS = {
    "free": 5,
    "pro": 100
}
```

To modify limits, update this dictionary.

## Testing

A dedicated test suite validates the system logic.

**Run All Quota Tests:**

```bash
pytest tests/test_quotas.py -v
```

### Test Coverage

1. **Rate Limiting**: Verifies that rapid requests trigger a 429 error.
2. **Quota Enforcement**: Verification that users cannot exceed their tier limits.
3. **Monthly Reset**: Verification that the quota resets correctly after the 30-day window.
