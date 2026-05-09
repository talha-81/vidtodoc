# Issue #14: Admin Panel API Endpoints

## Overview

This issue implements admin-only endpoints for system management, monitoring, and user administration. These endpoints provide the necessary tools for administrators to oversee the application's health, user base, and job processing queues.

## Features Implemented

### 1. Admin Role & Security

- **Strict Access Control**: All admin endpoints are protected by the `get_current_superuser` dependency, ensuring only users with `is_superuser=True` can access them.
- **Self-Lockout Prevention**: Logic added to prevent an admin from removing their own superuser status.

### 2. User Management (`/api/admin/users`)

- **List Users**: `GET /api/admin/users`
  - Retrieves a paginated list of all registered users.
  - Returns total count for frontend pagination.
- **Get User Details**: `GET /api/admin/users/{user_id}`
  - Fetches detailed information for a specific user.
- **Update User Role/Status**: `PUT /api/admin/users/{user_id}`
  - Allows admins to:
    - Activate/Deactivate accounts (`is_active`)
    - Promote/Demote admins (`is_superuser`)
    - Change user tiers (`tier`)

### 3. System Metrics (`/api/admin/metrics`)

- **Overview Stats**:
  - Total Users
  - Active Users
  - Total Jobs
  - Total Videos Processed
  - Total Video Duration (minutes)
  - Error Counts
- **Queue Health**: Snapshot of current job statuses (Pending, Processing, Completed, Failed).

### 4. Queue Monitoring (`/api/admin/queue-status`)

- Dedicated endpoint to poll the status of the job queue without fetching full system metrics.
- Useful for real-time dashboard updates.

### 5. Health Check (`/api/admin/health`)

- **Database Connectivity**: Verifies that the application can execute queries against the database (`SELECT 1`).
- Returns `healthy` or `unhealthy_db_connection`.

## Implementation Details

### Files Created/Modified

- `backend/api/admin.py`: Router containing all admin endpoints.
- `backend/main.py`: Registered `admin.router` under `/api` prefix.
- `backend/tests/test_admin.py`: Comprehensive test suite for admin functionality.

### Key Components

**Admin Dependency (`api/admin.py`):**

```python
async def get_current_superuser(
    current_user: User = Depends(get_current_active_user),
) -> User:
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, ...)
    return current_user
```

## Verification

- **Automated Tests**:
  - `backend/tests/test_admin.py` covers all endpoints.
  - Verified 403 Forbidden scenarios for normal users.
  - Verified 200 OK for superusers.
  - Validated response schemas (UserList, SystemMetrics).
- **Manual Verification**:
  - Verified correct routing under `/api/admin`.
  - Confirmed `get_db` dependency injection works correctly with global overrides in tests.

## Usage Example

**Get System Metrics:**

```http
GET /api/admin/metrics HTTP/1.1
Authorization: Bearer <superuser_token>
```

**Response:**

```json
{
  "total_users": 150,
  "active_users": 145,
  "total_jobs": 500,
  "queue_status": {
    "pending": 2,
    "processing": 1,
    "completed": 480,
    "failed": 17
  }
}
```
