# API Reference

Complete API reference for the Vid2Doc YouTube to Tutorial Converter backend.

## Base URL

- **Development**: `http://localhost:8000/api`
- **Production**: Configure via environment variables

## Authentication

Most endpoints require JWT authentication. Include the access token in the Authorization header:

```http
Authorization: Bearer <access_token>
```

### Token Lifecycle

- **Access tokens**: Valid for 30 minutes
- **Refresh tokens**: Valid for 7 days
- **Token rotation**: Refresh tokens are rotated on each refresh request

---

## Authentication Endpoints

### Register User

Create a new user account.

**Endpoint**: `POST /api/auth/register`

**Request Body**:

```json
{
  "username": "string",
  "email": "user@example.com",
  "password": "string"
}
```

**Response**: `201 Created`

```json
{
  "id": "uuid",
  "username": "string",
  "email": "user@example.com",
  "tier": "free",
  "credits": 200,
  "monthly_quota": 5,
  "monthly_request_count": 0,
  "is_active": true,
  "created_at": "2026-01-02T10:00:00"
}
```

**Rate Limit**: 5 requests per minute

**Errors**:

- `400 Bad Request`: Username or email already exists
- `422 Unprocessable Entity`: Invalid request data

---

### Login

Authenticate and receive access and refresh tokens.

**Endpoint**: `POST /api/auth/login`

**Request Body** (OAuth2 form):

```request
username=user@example.com
password=secretpassword
```

**Response**: `200 OK`

```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

**Rate Limit**: 10 requests per minute

**Errors**:

- `401 Unauthorized`: Invalid credentials
- `403 Forbidden`: User account is inactive

---

### Get Current User

Get information about the currently authenticated user.

**Endpoint**: `GET /api/auth/me`

**Headers**: Requires authentication

**Response**: `200 OK`

```json
{
  "id": "uuid",
  "username": "string",
  "email": "user@example.com",
  "tier": "free",
  "credits": 200,
  "monthly_quota": 5,
  "monthly_request_count": 2,
  "is_active": true,
  "created_at": "2026-01-02T10:00:00"
}
```

**Errors**:

- `401 Unauthorized`: Invalid or expired token

---

### Refresh Access Token

Obtain a new access token using a refresh token.

**Endpoint**: `POST /api/auth/refresh`

**Request Body**:

```json
{
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Response**: `200 OK`

```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

**Note**: Returns a new refresh token (token rotation)

**Errors**:

- `401 Unauthorized`: Invalid, expired, or revoked refresh token

---

### Logout

Revoke a refresh token (logout).

**Endpoint**: `POST /api/auth/logout`

**Headers**: Requires authentication

**Request Body**:

```json
{
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Response**: `200 OK`

```json
{
  "message": "Successfully logged out"
}
```

**Errors**:

- `401 Unauthorized`: Invalid token
- `404 Not Found`: Refresh token not found

---

## Video Processing Endpoints

### Start Video Processing

Create a new video processing job.

**Endpoint**: `POST /api/process`

**Headers**: Requires authentication

**Request Body**:

```json
{
  "youtube_url": "https://www.youtube.com/watch?v=VIDEO_ID"
}
```

**Response**: `200 OK`

```json
{
  "job_id": "uuid",
  "message": "Processing started"
}
```

**Rate Limits**:

- **Free tier**: 5 requests per hour
- **Pro tier**: 100 requests per hour

**Quota**:

- **Free tier**: 5 videos per month (40 credits each, 200 total)
- **Pro tier**: 100 videos per month (40 credits each, 4000 total)

**Errors**:

- `400 Bad Request`: Invalid YouTube URL
- `403 Forbidden`: Quota exceeded
- `429 Too Many Requests`: Rate limit exceeded

---

### Get Job Status

Check the status of a video processing job.

**Endpoint**: `GET /api/status/{job_id}`

**Headers**: Requires authentication

**Parameters**:

- `job_id` (path): UUID of the job

**Response**: `200 OK`

```json
{
  "status": "processing",
  "progress": 45,
  "message": "Analyzing video frames...",
  "video_title": "How to Build a React App",
  "created_at": "2026-01-02T10:00:00",
  "completed_at": null
}
```

**Status Values**:

- `pending`: Job queued
- `processing`: Job in progress
- `completed`: Job finished successfully
- `failed`: Job failed with error

**Errors**:

- `404 Not Found`: Job not found
- `401 Unauthorized`: Invalid token

---

### Get Tutorial Data

Retrieve the generated tutorial as JSON.

**Endpoint**: `GET /api/tutorial-data/{job_id}`

**Headers**: Requires authentication

**Parameters**:

- `job_id` (path): UUID of the completed job

**Response**: `200 OK`

```json
{
  "title": "How to Build a React App",
  "description": "A comprehensive guide...",
  "summary": "This tutorial covers...",
  "transcript": "Full video transcript...",
  "total_steps": 8,
  "steps": [
    {
      "step_number": 1,
      "timestamp": "0:15",
      "timestamp_seconds": 15,
      "title": "Install Node.js",
      "description": "First, download and install...",
      "image_path": "step_1_frame.jpg"
    }
  ]
}
```

**Errors**:

- `404 Not Found`: Job or tutorial not found
- `400 Bad Request`: Job not completed yet

---

### Get Tutorial HTML

Retrieve the generated tutorial as HTML.

**Endpoint**: `GET /api/tutorial/{job_id}`

**Headers**: Requires authentication

**Parameters**:

- `job_id` (path): UUID of the completed job

**Response**: `200 OK` (HTML content)

**Errors**:

- `404 Not Found`: Job or tutorial HTML not found
- `400 Bad Request`: Job not completed yet

---

## Download Endpoints

### Download PDF

Generate and download the tutorial as a PDF file.

**Endpoint**: `GET /api/download-pdf/{job_id}`

**Headers**: Requires authentication

**Parameters**:

- `job_id` (path): UUID of the completed job

**Response**: `200 OK` (PDF file)

**Headers**:

- `Content-Type`: `application/pdf`
- `Content-Disposition`: `attachment; filename="Tutorial_Title.pdf"`

**Errors**:

- `404 Not Found`: Job or tutorial not found
- `400 Bad Request`: Job not completed yet
- `500 Internal Server Error`: PDF generation failed

---

### Get Image

Retrieve a frame image from the tutorial.

**Endpoint**: `GET /api/image/{job_id}/{filename}`

**Parameters**:

- `job_id` (path): UUID of the job
- `filename` (path): Image filename (e.g., `step_1_frame.jpg`)

**Response**: `200 OK` (JPEG image)

**Headers**:

- `Content-Type`: `image/jpeg`

**Note**: This endpoint is public to allow browser image tags to work

**Errors**:

- `404 Not Found`: Job or image not found

---

## User Management Endpoints

### Get User Profile

Get the current user's profile.

**Endpoint**: `GET /api/user/profile`

**Headers**: Requires authentication

**Response**: `200 OK`

```json
{
  "id": "uuid",
  "username": "johndoe",
  "email": "john@example.com",
  "tier": "pro",
  "credits": 3920,
  "monthly_quota": 100,
  "monthly_request_count": 2,
  "is_active": true,
  "created_at": "2026-01-01T00:00:00"
}
```

**Rate Limit**: 30 requests per minute

---

### Update User Profile

Update the current user's profile information.

**Endpoint**: `PUT /api/user/profile`

**Headers**: Requires authentication

**Request Body**:

```json
{
  "username": "newusername",
  "email": "newemail@example.com"
}
```

**Response**: `200 OK`

```json
{
  "id": "uuid",
  "username": "newusername",
  "email": "newemail@example.com",
  "tier": "pro",
  "credits": 3920,
  "monthly_quota": 100,
  "monthly_request_count": 2,
  "is_active": true,
  "created_at": "2026-01-01T00:00:00"
}
```

**Errors**:

- `400 Bad Request`: Username or email already exists

---

### Upgrade User Tier

Upgrade or change the user's tier.

**Endpoint**: `POST /api/user/upgrade`

**Headers**: Requires authentication

**Request Body**:

```json
{
  "tier": "pro"
}
```

**Response**: `200 OK`

```json
{
  "id": "uuid",
  "username": "johndoe",
  "email": "john@example.com",
  "tier": "pro",
  "credits": 4000,
  "monthly_quota": 100,
  "monthly_request_count": 0,
  "is_active": true,
  "created_at": "2026-01-01T00:00:00"
}
```

**Tier Options**:

- `free`: 200 credits, 5 videos/month
- `pro`: 4000 credits, 100 videos/month

---

### Get User Statistics

Get statistics about the user's account.

**Endpoint**: `GET /api/user/stats`

**Headers**: Requires authentication

**Response**: `200 OK`

```json
{
  "total_jobs": 15,
  "completed_jobs": 12,
  "failed_jobs": 3,
  "total_video_duration_minutes": 180,
  "account_age_days": 45
}
```

---

### Get User History

Get the user's job processing history with pagination and search.

**Endpoint**: `GET /api/user/history`

**Headers**: Requires authentication

**Query Parameters**:

- `page` (int): Page number (default: 1)
- `size` (int): Items per page (default: 10, max: 100)
- `search` (string): Search query for video titles
- `sort` (string): Sort order - `asc` or `desc` (default: `desc`)

**Response**: `200 OK`

```json
{
  "items": [
    {
      "job_id": "uuid",
      "youtube_url": "https://youtube.com/watch?v=...",
      "video_title": "Tutorial Title",
      "status": "completed",
      "created_at": "2026-01-02T10:00:00",
      "completed_at": "2026-01-02T10:15:00"
    }
  ],
  "total": 15,
  "page": 1,
  "size": 10,
  "pages": 2
}
```

---

### Get User Analytics

Get analytics data including quotas, trends, and activity distribution.

**Endpoint**: `GET /api/user/analytics`

**Headers**: Requires authentication

**Response**: `200 OK`

```json
{
  "quota": {
    "used": 40,
    "total": 200,
    "percentage": 20
  },
  "monthly_usage": {
    "used": 1,
    "limit": 5,
    "percentage": 20
  },
  "trend_data": [
    { "date": "2026-01-01", "count": 2 },
    { "date": "2026-01-02", "count": 1 }
  ],
  "activity_distribution": [
    { "status": "completed", "count": 8 },
    { "status": "failed", "count": 1 }
  ]
}
```

---

## Admin Endpoints

All admin endpoints require superuser privileges.

### Get System Metrics

Get system-wide metrics and statistics.

**Endpoint**: `GET /api/admin/metrics`

**Headers**: Requires authentication (superuser)

**Response**: `200 OK`

```json
{
  "daily_active_users": 42,
  "total_jobs_today": 156,
  "total_users": 1250,
  "total_jobs": 5432,
  "completed_jobs": 4890,
  "failed_jobs": 542
}
```

---

### Get All Users

List all users with pagination.

**Endpoint**: `GET /api/admin/users`

**Headers**: Requires authentication (superuser)

**Query Parameters**:

- `skip` (int): Offset (default: 0)
- `limit` (int): Max items (default: 100)

**Response**: `200 OK`

```json
{
  "users": [
    {
      "id": "uuid",
      "username": "user1",
      "email": "user1@example.com",
      "tier": "free",
      "is_active": true,
      "created_at": "2026-01-01T00:00:00"
    }
  ],
  "total": 1250
}
```

---

### Get User by ID

Get detailed information about a specific user.

**Endpoint**: `GET /api/admin/users/{user_id}`

**Headers**: Requires authentication (superuser)

**Parameters**:

- `user_id` (path): UUID of the user

**Response**: `200 OK`

```json
{
  "id": "uuid",
  "username": "johndoe",
  "email": "john@example.com",
  "tier": "pro",
  "credits": 3920,
  "monthly_quota": 100,
  "monthly_request_count": 8,
  "is_active": true,
  "created_at": "2026-01-01T00:00:00"
}
```

---

### Update User

Update a user's information (admin only).

**Endpoint**: `PUT /api/ admin/users/{user_id}`

**Headers**: Requires authentication (superuser)

**Parameters**:

- `user_id` (path): UUID of the user

**Request Body**:

```json
{
  "tier": "pro",
  "is_active": true
}
```

**Response**: `200 OK`

---

### Get Error Logs

Retrieve system error logs.

**Endpoint**: `GET /api/admin/errors`

**Headers**: Requires authentication (superuser)

**Query Parameters**:

- `limit` (int): Max errors to return (default: 100)

**Response**: `200 OK`

```json
[
  {
    "timestamp": "2026-01-02T10:30:00",
    "level": "ERROR",
    "message": "Video download failed",
    "job_id": "uuid",
    "user_id": "uuid"
  }
]
```

---

### Get Queue Status

Get the current job queue status.

**Endpoint**: `GET /api/admin/queue-status`

**Headers**: Requires authentication (superuser)

**Response**: `200 OK`

```json
{
  "pending_jobs": 5,
  "processing_jobs": 2,
  "completed_jobs_today": 150,
  "failed_jobs_today": 3
}
```

---

### Get Health Status

Check backend health and database connectivity.

**Endpoint**: `GET /api/admin/health`

**Headers**: Requires authentication (superuser)

**Response**: `200 OK`

```json
{
  "status": "healthy",
  "database": "connected",
  "timestamp": "2026-01-02T10:35:00"
}
```

---

### Cleanup Expired Tokens

Manually trigger cleanup of expired refresh tokens.

**Endpoint**: `POST /api/admin/cleanup-tokens`

**Headers**: Requires authentication (superuser)

**Response**: `200 OK`

```json
{
  "message": "Token cleanup completed",
  "deleted_count": 42
}
```

---

## Error Responses

All endpoints return consistent error responses:

```json
{
  "detail": "Error message",
  "error_type": "error_category"
}
```

### Common Error Types

- `job_not_found`: Job does not exist
- `tutorial_not_found`: Tutorial does not exist
- `file_not_found`: File does not exist
- `invalid_job_status`: Job is not in the expected status
- `processing_error`: Error during video processing
- `video_download_error`: Failed to download video
- `ai_service_error`: OpenAI API error
- `application_error`: General application error

### HTTP Status Codes

- `200 OK`: Request successful
- `201 Created`: Resource created successfully
- `400 Bad Request`: Invalid request data
- `401 Unauthorized`: Authentication required or failed
- `403 Forbidden`: Insufficient permissions or quota exceeded
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Validation error
- `429 Too Many Requests`: Rate limit exceeded
- `500 Internal Server Error`: Server error
- `503 Service Unavailable`: External service (OpenAI) unavailable

---

## Rate Limit Headers

All rate-limited endpoints include headers showing current limits:

```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1704196800
```

---

## Interactive API Documentation

FastAPI provides interactive API documentation:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
