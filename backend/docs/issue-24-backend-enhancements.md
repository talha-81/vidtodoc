# Issue 24: Backend Enhancements (Job Deletion, Quota Refund, Rate Limiting)

This document details the implementation of backend enhancements for Job Deletion, Quota Refunds, and Rate Limiting logic.

## 1. Job Deletion Logic

### Deletion Endpoint

`DELETE /api/jobs/{job_id}`

### Description

Allows users to delete their own video processing jobs and associated data. Admins (superusers) can delete any job.

### Deletion Implementation

- **Route Handler**: `api/video.py::delete_job`
- **Permissions**:
  - Checks if `current_user.id` matches the job's `user_id`.
  - If mismatch, checks `current_user.is_superuser`.
  - Returns `404 Not Found` for unauthorized attempts to prevent ID enumeration/leaking existence.
- **Repository**: `JobRepository.delete_job` handles the database removal.

### Deletion Tests

- `test_delete_job_success`: Verifies owner can delete.
- `test_delete_job_not_found`: Verifies 404 for non-existent IDs.
- `test_delete_job_unauthorized`: Verifies non-owners receive 404 (security best practice).

## 2. Quota Refund Logic

### Refund Trigger

Quota is incremented when a job starts. If the background processing task fails explicitly (e.g., download error, AI service failure), the quota is refunded.

### Refund Implementation

- **Mechanism**: Wrapped in `try/except` block within `process_video_task`.
- **Logic**:
  1. Catch generic `Exception` during processing.
  2. Mark job as `FAILED` via `JobRepository.fail_job`.
  3. Retrieve the user associated with the job.
  4. Decrement `user.monthly_request_count` by 1 (ensuring it doesn't go below 0).
  5. Commit transaction.
- **Location**: `backend/api/video.py`

### Refund Tests

- `test_quota_refund_on_failure`: Simulates failure and asserts `monthly_request_count` is restored.
- `test_quota_not_negative`: Ensures refund doesn't cause underflow.

## 3. Rate Limiting & Tier Limits

### Rate Limit Logic

Rate limits differ based on the user's tier (Free vs Pro) and are enforced via `slowapi` middleware.

### Tier Limits

- **Anonymous**: `5/minute` (General API protection)
- **Free Tier**: `5/hour` (Video processing)
- **Pro Tier**: `100/hour` (Video processing)

### Rate Limit Implementation

- **Key Extraction**: `middleware/rate_limit.py::get_rate_limit_key`
  - Extracts User ID from JWT `sub` claim.
  - Handles expired tokens gracefully by falling back to IP address (prevents bypass via expired tokens).
- **Tier Detection**: `middleware/rate_limit.py::get_user_tier_limit`
  - Decodes JWT to read `tier` claim ("free" or "pro").
  - Returns appropriate rate limit string configuration.

### Rate Limit Tests

- `test_get_user_tier_limit_*`: Unit tests for tier detection logic.
- `test_rate_limit_key_*`: Unit tests for key extraction stability.

## Final Verification

All features are verified by integration tests in `backend/tests/integration/test_scope_features.py`.
