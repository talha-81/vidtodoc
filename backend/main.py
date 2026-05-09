import os  # noqa: F401
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from dotenv import load_dotenv
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from api import video, status, download, auth, admin, user, ai
from middleware.logging import LoggingMiddleware
from middleware.security_headers import SecurityHeadersMiddleware
from core.config import settings
from middleware.rate_limit import limiter
from core.exceptions import (
    JobNotFoundException,
    TutorialNotFoundException,
    ProcessingException,
    InvalidJobStatusException,
    FileNotFoundException,
    VideoDownloadException,
    AIServiceException,
    AppException,
)

# Load environment variables
load_dotenv()

# Initialize FastAPI app


# Startup and shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.
    """
    # Startup: Start background scheduler
    from services.scheduler import start_scheduler

    start_scheduler()

    yield

    # Shutdown: Stop background scheduler
    from services.scheduler import stop_scheduler

    stop_scheduler()


app = FastAPI(
    title="Vid2Doc - YouTube to Tutorial Converter",
    description="""
## Convert YouTube videos into structured, step-by-step tutorials with AI

Vid2Doc uses advanced AI models to automatically transcribe videos, analyze frames, 
and generate comprehensive PDF tutorials with screenshots and clickable timestamps.

### Features

* 🎙️ **AI Transcription** - Whisper model for accurate audio transcription
* 🧠 **Smart Structuring** - GPT-4o-mini organizes content into logical steps
* 🖼️ **Frame Selection** - AI vision selects the most relevant video frames
* 📄 **PDF Export** - Professional PDFs with timestamps and screenshots
* 🔐 **Authentication** - Secure JWT-based auth with refresh tokens
* 💳 **Credit System** - Usage tracking with free and pro tiers

### Rate Limits

- **Free Tier**: 5 requests/hour for video processing
- **Pro Tier**: 100 requests/hour for video processing
- All tiers: Rate limited on authentication and user endpoints.
    """,
    version="1.0.0",
    lifespan=lifespan,
    tags_metadata=[
        {
            "name": "auth",
            "description": "Authentication endpoints for user registration, login, and token management",
        },
        {
            "name": "user",
            "description": "User profile management, statistics, history, and analytics",
        },
        {
            "name": "video",
            "description": "Video processing endpoints to convert YouTube videos into tutorials",
        },
        {
            "name": "status",
            "description": "Job status tracking and tutorial retrieval",
        },
        {
            "name": "download",
            "description": "Download endpoints for PDFs and tutorial images",
        },
        {
            "name": "admin",
            "description": "Admin-only endpoints for system monitoring and user management",
        },
    ],
)

# Add rate limiter to app state
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS middleware - use configured origins instead of wildcard
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"],
)

# GZip compression middleware (compresses responses > 1000 bytes)
app.add_middleware(GZipMiddleware, minimum_size=1000)

# Security Headers Middleware
app.add_middleware(SecurityHeadersMiddleware, enable_hsts=settings.ENABLE_HSTS)

# Logging Middleware (Must be added last to be executed first)
app.add_middleware(LoggingMiddleware)

# Mount guide directory for static documentation
guide_path = Path(__file__).parent / "guide"
if guide_path.exists():
    app.mount("/guide", StaticFiles(directory=str(guide_path)), name="guide")


# Exception handlers


@app.exception_handler(JobNotFoundException)
async def job_not_found_handler(request: Request, exc: JobNotFoundException):
    return JSONResponse(
        status_code=404,
        content={"detail": exc.message, "error_type": "job_not_found", **exc.details},
    )


@app.exception_handler(TutorialNotFoundException)
async def tutorial_not_found_handler(request: Request, exc: TutorialNotFoundException):
    return JSONResponse(
        status_code=404,
        content={
            "detail": exc.message,
            "error_type": "tutorial_not_found",
            **exc.details,
        },
    )


@app.exception_handler(FileNotFoundException)
async def file_not_found_handler(request: Request, exc: FileNotFoundException):
    return JSONResponse(
        status_code=404,
        content={"detail": exc.message, "error_type": "file_not_found", **exc.details},
    )


@app.exception_handler(InvalidJobStatusException)
async def invalid_job_status_handler(request: Request, exc: InvalidJobStatusException):
    return JSONResponse(
        status_code=400,
        content={
            "detail": exc.message,
            "error_type": "invalid_job_status",
            **exc.details,
        },
    )


@app.exception_handler(ProcessingException)
async def processing_exception_handler(request: Request, exc: ProcessingException):
    return JSONResponse(
        status_code=500,
        content={
            "detail": exc.message,
            "error_type": "processing_error",
            **exc.details,
        },
    )


@app.exception_handler(VideoDownloadException)
async def video_download_exception_handler(
    request: Request, exc: VideoDownloadException
):
    return JSONResponse(
        status_code=400,
        content={
            "detail": exc.message,
            "error_type": "video_download_error",
            **exc.details,
        },
    )


@app.exception_handler(AIServiceException)
async def ai_service_exception_handler(request: Request, exc: AIServiceException):
    return JSONResponse(
        status_code=503,
        content={
            "detail": exc.message,
            "error_type": "ai_service_error",
            **exc.details,
        },
    )


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=500,
        content={
            "detail": exc.message,
            "error_type": "application_error",
            **exc.details,
        },
    )


# Include routers
app.include_router(auth.router, prefix="/api", tags=["auth"])
app.include_router(user.router, prefix="/api", tags=["user"])
app.include_router(admin.router, prefix="/api", tags=["admin"])
app.include_router(video.router, prefix="/api", tags=["video"])
app.include_router(status.router, prefix="/api", tags=["status"])
app.include_router(download.router, prefix="/api", tags=["download"])
app.include_router(ai.router, prefix="/api/ai", tags=["ai"])


# Main endpoint
@app.get("/")
async def root():
    return {
        "message": "YouTube to Tutorial API",
        "version": "1.0.0",
        "endpoints": {
            "process": "POST /api/process",
            "status": "GET /api/status/{job_id}",
            "tutorial": "GET /api/tutorial/{job_id}",
            "download_pdf": "GET /api/download-pdf/{job_id}",
        },
    }


# Health Endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=settings.HOST, port=settings.PORT, reload=settings.DEBUG)
