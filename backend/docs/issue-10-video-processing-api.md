# Video Processing API Endpoints (Issue #9)

**status**: solved
This document describes the video processing workflow API endpoints for job creation, status tracking, and tutorial data retrieval.

## Overview

The video processing API provides endpoints to:
- Create video processing jobs
- Track job status and progress
- Retrieve tutorial data when processing completes

All endpoints require JWT authentication via Bearer token.

## Authentication

All video processing endpoints require a valid JWT access token obtained through the `/api/auth/login` endpoint.

**Header Format:**
```
Authorization: Bearer <access_token>
```

## Endpoints

### POST /api/process

Create a new video processing job.

**Rate Limit:** Not currently enforced

**Request Body:**
```json
{
  "youtube_url": "https://www.youtube.com/watch?v=VIDEO_ID"
}
```

**Request Example:**
```bash
curl -X POST http://localhost:8000/api/process \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}'
```

**Response (200 OK):**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Processing started"
}
```

**Error Responses:**
- `401 Unauthorized` - Missing or invalid authentication token
- `422 Validation Error` - Invalid request body

**Processing Flow:**
1. Job is created in database with `PENDING` status
2. Background task starts processing the video
3. Status transitions: `PENDING` → `DOWNLOADING` → `PROCESSING` → `COMPLETED` or `FAILED`

---

### GET /api/status/{job_id}

Get the current status and progress of a processing job.

**Rate Limit:** Not currently enforced

**Path Parameters:**
- `job_id` (string, UUID): Unique job identifier

**Request Example:**
```bash
curl -X GET http://localhost:8000/api/status/550e8400-e29b-41d4-a716-446655440000 \
  -H "Authorization: Bearer <access_token>"
```

**Response (200 OK):**
```json
{
  "status": "processing",
  "progress": 75,
  "message": "Analyzing video frames",
  "video_title": "How to Build a REST API",
  "created_at": "2024-01-15T10:30:00Z",
  "completed_at": null
}
```

**Status Values:**
- `pending` - Job created, waiting to start
- `downloading` - Downloading video from YouTube
- `processing` - Processing video (transcription, frame extraction, etc.)
- `completed` - Processing finished successfully
- `failed` - Processing failed with error

**Error Responses:**
- `401 Unauthorized` - Missing or invalid authentication token
- `400 Bad Request` - Invalid job ID format
- `404 Not Found` - Job not found

---

### GET /api/tutorial-data/{job_id}

Retrieve tutorial data in JSON format for a completed job.

**Rate Limit:** Not currently enforced

**Path Parameters:**
- `job_id` (string, UUID): Unique job identifier

**Request Example:**
```bash
curl -X GET http://localhost:8000/api/tutorial-data/550e8400-e29b-41d4-a716-446655440000 \
  -H "Authorization: Bearer <access_token>"
```

**Response (200 OK):**
```json
{
  "title": "How to Build a REST API",
  "description": "A complete guide to building REST APIs with Python",
  "summary": "This tutorial covers API design, implementation, and best practices.",
  "transcript": "Full video transcript here...",
  "total_steps": 5,
  "steps": [
    {
      "step_number": 1,
      "timestamp": 10.5,
      "title": "Setup Development Environment",
      "description": "Install Python and required dependencies",
      "image_path": "/path/to/step1.jpg"
    },
    {
      "step_number": 2,
      "timestamp": 45.2,
      "title": "Create Project Structure",
      "description": "Set up the basic folder structure for the API",
      "image_path": "/path/to/step2.jpg"
    }
    // ... more steps
  ]
}
```

**Error Responses:**
- `401 Unauthorized` - Missing or invalid authentication token
- `400 Bad Request` - Job is not completed (status check required)
- `404 Not Found` - Job not found or tutorial data not available

---

### GET /api/tutorial/{job_id}

Retrieve tutorial as HTML for a completed job (bonus endpoint).

**Rate Limit:** Not currently enforced

**Path Parameters:**
- `job_id` (string, UUID): Unique job identifier

**Request Example:**
```bash
curl -X GET http://localhost:8000/api/tutorial/550e8400-e29b-41d4-a716-446655440000 \
  -H "Authorization: Bearer <access_token>"
```

**Response (200 OK):**
Returns HTML content with the complete tutorial including styling and images.

**Error Responses:**
- `401 Unauthorized` - Missing or invalid authentication token
- `400 Bad Request` - Job is not completed
- `404 Not Found` - Job not found, tutorial not found, or HTML file missing

---

## Complete Workflow Example

### 1. Register and Login

```bash
# Register
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "johndoe",
    "password": "securepassword123"
  }'

# Login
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

### 2. Start Video Processing

```bash
curl -X POST http://localhost:8000/api/process \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..." \
  -H "Content-Type: application/json" \
  -d '{"youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}'
```

Response:
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Processing started"
}
```

### 3. Poll Job Status

```bash
curl -X GET http://localhost:8000/api/status/550e8400-e29b-41d4-a716-446655440000 \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

Keep polling until status is `completed`:
```json
{
  "status": "completed",
  "progress": 100,
  "message": "Processing completed successfully",
  "video_title": "Rick Astley - Never Gonna Give You Up",
  "created_at": "2024-01-15T10:30:00Z",
  "completed_at": "2024-01-15T10:35:00Z"
}
```

### 4. Retrieve Tutorial Data

```bash
curl -X GET http://localhost:8000/api/tutorial-data/550e8400-e29b-41d4-a716-446655440000 \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

### 5. Get Tutorial HTML

```bash
curl -X GET http://localhost:8000/api/tutorial/550e8400-e29b-41d4-a716-446655440000 \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..." \
  --output tutorial.html
```

## Error Handling

All endpoints follow consistent error handling patterns:

### Authentication Errors (401)
```json
{
  "detail": "Could not validate credentials"
}
```

### Validation Errors (422)
```json
{
  "detail": [
    {
      "loc": ["body", "youtube_url"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### Not Found Errors (404)
```json
{
  "detail": "Job not found",
  "error_type": "job_not_found"
}
```

### Invalid Status Errors (400)
```json
{
  "detail": "Invalid job status. Expected: completed, Current: processing",
  "error_type": "invalid_status"
}
```

## Status Transitions

```
PENDING
   ↓
DOWNLOADING (Video download from YouTube)
   ↓
PROCESSING (Transcription, frame extraction, AI structuring)
   ↓
COMPLETED ✓
   or
FAILED ✗
```

## Implementation Notes

- Jobs are processed asynchronously using FastAPI BackgroundTasks
- Video processing includes:
  - YouTube video download
  - Audio transcription (Whisper)
  - Frame extraction and analysis
  - AI-powered content structuring (GPT-4o-mini)
  - HTML and PDF generation
- Jobs are associated with authenticated users
- Tutorial data is stored in PostgreSQL database
- Generated files (HTML, PDF, images) are stored on disk

## Testing

Run the test suite for video processing endpoints (Verified 13/13 passing):

```bash
cd backend

# Run only video processing tests
pytest tests/test_video_processing.py -v

# Run all tests
pytest tests/ -v
```

## Related Documentation

- [User Management API](issue-8-user-management.md)
- [Authentication API](issue-7-jwt-authentication.md)
