# User Management API Endpoints (Issue #9)

This document describes the user management API endpoints for profile and statistics management.

## Overview

**ststus**: solved
The user management API provides three authenticated endpoints:

- `GET /api/user/profile` - Retrieve current user's profile
- `PUT /api/user/profile` - Update current user's profile  
- `GET /api/user/stats` - Get current user's statistics

All endpoints require JWT authentication via Bearer token.

## Authentication

All user management endpoints require a valid JWT access token obtained through the `/api/auth/login` endpoint.

**Header Format:**

```text
Authorization: Bearer <access_token>
```

## Endpoints

### GET /api/user/profile

Retrieve the current authenticated user's profile information.

**Rate Limit:** 10 requests/minute

**Request:**

```bash
curl -X GET http://localhost:8000/api/user/profile \
  -H "Authorization: Bearer <access_token>"
```

**Response (200 OK):**

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "username": "johndoe",
  "is_active": true,
  "is_superuser": false,
  "created_at": "2024-01-15T10:30:00Z"
}
```

**Error Responses:**

- `401 Unauthorized` - Missing or invalid authentication token
- `400 Bad Request` - User account is inactive

---

### PUT /api/user/profile

Update the current authenticated user's profile information (email and/or username).

**Rate Limit:** 5 requests/minute

**Request Body:**

```json
{
  "email": "newemail@example.com",    // Optional
  "username": "newusername"           // Optional
}
```

At least one field must be provided.

**Validation Rules:**

- `email`: Must be a valid email format
- `username`: 3-100 characters

**Request:**

```bash
curl -X PUT http://localhost:8000/api/user/profile \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newemail@example.com",
    "username": "newusername"
  }'
```

**Response (200 OK):**

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "newemail@example.com",
  "username": "newusername",
  "is_active": true,
  "is_superuser": false,
  "created_at": "2024-01-15T10:30:00Z"
}
```

**Error Responses:**

- `401 Unauthorized` - Missing or invalid authentication token
- `400 Bad Request` - Email already registered, username already taken, or no fields provided
- `422 Validation Error` - Invalid email format or username length

**Example Error Response (400):**

```json
{
  "detail": "Email already registered"
}
```

**Example Validation Error (422):**

```json
{
  "detail": [
    {
      "loc": ["body", "username"],
      "msg": "ensure this value has at least 3 characters",
      "type": "value_error.any_str.min_length"
    }
  ]
}
```

---

### GET /api/user/stats

Get statistics for the current authenticated user.

**Rate Limit:** 10 requests/minute

**Request:**

```bash
curl -X GET http://localhost:8000/api/user/stats \
  -H "Authorization: Bearer <access_token>"
```

**Response (200 OK):**

```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "johndoe",
  "email": "user@example.com",
  "total_jobs": 15,
  "completed_jobs": 12,
  "failed_jobs": 2,
  "total_video_duration_minutes": 145.5,
  "account_age_days": 45,
  "created_at": "2024-01-15T10:30:00Z"
}
```

**Statistics Definitions:**

- `total_jobs`: Total number of video processing jobs created by the user
- `completed_jobs`: Number of jobs with status "completed"
- `failed_jobs`: Number of jobs with status "failed"
- `total_video_duration_minutes`: Sum of all processed video durations in minutes
- `account_age_days`: Number of days since account creation

**Error Responses:**

- `401 Unauthorized` - Missing or invalid authentication token
- `400 Bad Request` - User account is inactive

---

## Rate Limiting

All endpoints are rate-limited to prevent abuse:

- `GET /api/user/profile`: 10 requests/minute
- `PUT /api/user/profile`: 5 requests/minute
- `GET /api/user/stats`: 10 requests/minute

When rate limit is exceeded, the API returns:

```text
HTTP 429 Too Many Requests
```

## Complete Workflow Example

### 1. Register a new user

```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "johndoe",
    "password": "securepassword123"
  }'
```

### 2. Login to get access token

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -F "username=johndoe" \
  -F "password=securepassword123"
```

Response:

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 3. Get user profile

```bash
curl -X GET http://localhost:8000/api/user/profile \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

### 4. Update profile

```bash
curl -X PUT http://localhost:8000/api/user/profile \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..." \
  -H "Content-Type: application/json" \
  -d '{"email": "newemail@example.com"}'
```

### 5. Get user statistics

```bash
curl -X GET http://localhost:8000/api/user/stats \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

## Testing

Run the test suite for user management endpoints:

```bash
# Run only user management tests
pytest backend/tests/test_user.py -v

# Run all tests to ensure no regressions
pytest backend/tests/ -v
```

## Error Handling

All endpoints follow consistent error handling patterns:

### Authentication Errors

```json
{
  "detail": "Could not validate credentials"
}
```

### Validation Errors

```json
{
  "detail": [
    {
      "loc": ["body", "field_name"],
      "msg": "error message",
      "type": "error_type"
    }
  ]
}
```

### Business Logic Errors

```json
{
  "detail": "Error message describing what went wrong"
}
```

## Implementation Notes

- All endpoints use the `get_current_active_user` dependency for authentication
- Profile updates check for unique email and username constraints
- Statistics are calculated in real-time from the database
- Video duration is converted from seconds to minutes in the response
- Account age is calculated as full days (not including partial days)
