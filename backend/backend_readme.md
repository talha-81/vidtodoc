# Vid2Doc Backend 🎥 → 📚

Transform YouTube videos into structured, step-by-step tutorials with AI-powered content organization and intelligent frame selection.

**FastAPI backend** with PostgreSQL, JWT authentication, rate limiting, and optimized performance (230+ req/s).

## ✨ Features

- 🎬 **YouTube Video Processing**: Download and process any YouTube video
- 🗣️ **Audio Transcription**: Automatic transcription using OpenAI Whisper
- 🤖 **AI-Powered Structuring**: GPT-4o-mini organizes content into logical steps
- 🖼️ **Intelligent Frame Selection**: Vision AI selects the most relevant frame for each step
- 🔐 **User Authentication**: JWT-based authentication with refresh tokens and rate limiting
- ✉️ **Email Verification**: Secure account verification and password recovery via Brevo SMTP
- 👤 **User Management**: Profile management, history tracking, and usage statistics
- 💳 **Credit-Based Quotas**: Usage tracking via credits (40 credits per video) instead of raw counts
- ⬆️ **Plan Upgrade API**: Endpoint for upgrading user tiers (Free: 200 credits, Pro: 4,000 credits)
- 📊 **Analytics API**: Comprehensive analytics with credit quotas, usage trends, and activity distribution
- 🌐 **Interactive HTML Tutorials**: Responsive design with dark/light themes
- 📄 **PDF Export**: Professional print-ready tutorials with embedded images and clickable video links
- ⚡ **Async Processing**: Background task handling for efficient processing
- 📊 **Progress Tracking**: Real-time status updates
- 🗑️ **Job Management**: Delete jobs with automatic quota refunds for failed processes
- 🗜️ **GZip Compression**: 60-80% reduction in response payload size
- 🚀 **High Performance**: Optimized queries (3x faster), 230+ req/s throughput, sub-50ms API responses

## 🏗️ Architecture

This project follows a modular architecture with clear separation of concerns:

```text
├── api/              # API endpoints and route handlers
├── core/             # Configuration and settings
├── models/           # Data models and schemas
├── repositories/     # Database access layer
├── alembic/          # Database migrations
├── services/         # Business logic services
│   ├── video_processor.py      # Video download & frame extraction
│   ├── transcription.py        # Audio transcription
│   ├── ai_service.py          # OpenAI integration
│   ├── tutorial_processor.py  # Main orchestrator
│   ├── html_generator.py      # HTML generation
│   └── pdf_generator.py       # PDF generation
├── utils/            # Utility modules
└── docs/             # Documentation
```

## 📋 To-Do List

### ✅ Completed

- [x] Modularize codebase into separate services
- [x] Implement video downloading and frame extraction
- [x] Add audio transcription with Whisper
- [x] Integrate OpenAI GPT for tutorial structuring
- [x] Implement vision-based frame selection
- [x] Create HTML generator with theming support
- [x] Add PDF export functionality
- [x] Implement status tracking system
- [x] Create comprehensive documentation
- [x] Add logging infrastructure (Structured JSON Logs, Request Tracing)
- [x] Windows/WSL Compatibility (Robust Logger handles volume permissions)
- [x] Database integration with PostgreSQL
- [x] Add user authentication (JWT with refresh tokens)
- [x] Frontend-Backend Integration (CORS, API Client, Error Handling)
- [x] Add rate limiting
- [x] Implement Email Verification & Password Recovery
- [x] User Quota System (Tier-based limits & monthly reset)
- [x] User profile management API
- [x] User history and pagination API
- [x] User statistics tracking API
- [x] Analytics API with credit-based quotas
- [x] Plan upgrade endpoint (Free/Pro tier switching)
- [x] Enhanced PDF Generation (YouTube links, clickable timestamps)
- [x] Database query optimization (Indexes, Pooling, ~236 RPS)
- [x] Comprehensive testing suite (>80% coverage)
- [x] Comprehensive testing suite (>80% coverage)
- [x] Video processing bug fixes
- [x] Job Deletion & Quota Refunds
- [x] Tier-based Rate Limiting (Free/Pro)

### 🚧 In Progress

- [ ] WebSocket support for real-time updates
- [ ] Caching layer (Redis)

### 📝 Planned

- [x] Create admin dashboard
- [ ] Implement job cleanup scheduler
- [ ] Add multi-language support
- [ ] Create Docker deployment
- [ ] Add CI/CD pipeline
- [ ] Implement analytics tracking

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- PostgreSQL 13+
- wkhtmltopdf (for PDF generation)
- OpenAI API key
- tiktoken (for token optimization - included in requirements)

### Installation

1. **Clone the repository**

```bash
git clone <repository-url>
cd project v2t
```

1. **Install dependencies**

```bash
pip install -r backend/backend_requirements.txt
```

1. **Install wkhtmltopdf**

- **Windows**: Download from [wkhtmltopdf.org](https://wkhtmltopdf.org/downloads.html)
- **macOS**: `brew install wkhtmltopdf`
- **Linux**: `sudo apt-get install wkhtmltopdf`

1. **Database Setup**

- Install PostgreSQL and make sure it is running
- Create a database (e.g., `vid2doc`)
- Apply database migrations:

```bash
cd backend
alembic upgrade head
# Note: In Docker, this runs automatically on startup.
```

1. **Configure environment variables**

```bash
cp .env.example .env
# Edit .env in the project root and add your OpenAI API key and Database credentials
cd backend
```

**Required Environment Variables:**

- `OPENAI_API_KEY` - Your OpenAI API key (required)
- `DATABASE_URL` - PostgreSQL connection string (e.g., `postgresql://user:password@localhost/vid2doc`)

**Optional Environment Variables:**

- `WHISPER_MODEL` - Whisper model size (default: `tiny`)
- `GPT_MODEL` - OpenAI model (default: `gpt-4o-mini`)
- `FRAME_INTERVAL` - Frame extraction interval in seconds (default: `10`)
- `MAX_CANDIDATE_FRAMES` - Max frames to analyze per step (default: `8`)
- `HOST`, `PORT`, `DEBUG` - Server configuration
- `PDF_PAGE_SIZE`, `PDF_MARGIN`, `PDF_DPI` - PDF generation settings

### Running the Application

```bash
# Option 1: Local Python
cd backend
python main.py

# Option 2: Docker
cd ..
docker-compose up --build

```

The API will be available at `http://localhost:8000`

#### Docker Data Storage

When running with Docker, job files and logs are stored in **Docker named volumes** (not in your project folder):

```bash
# View job files
docker-compose exec backend ls -la /app/jobs

# Copy files from container to your machine
docker cp vid2doc-backend:/app/jobs ./local-backup

# Access container shell
docker-compose exec backend bash
```

**Why named volumes?** Cross-platform compatibility - works consistently on Windows, Mac, and Linux without permission issues. See [Issue #27 Documentation](docs/issue-27-docker-permissions-fix.md).

### API Documentation

Access the interactive API documentation at:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

For detailed API documentation, see [API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md).

## 📖 Usage Examples

### Process a Video

```bash
curl -X POST "http://localhost:8000/api/process" \
  -H "Content-Type: application/json" \
  -d '{"youtube_url": "https://www.youtube.com/watch?v=VIDEO_ID"}'
```

Response:

```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Processing started"
}
```

### Check Status

```bash
curl "http://localhost:8000/api/status/550e8400-e29b-41d4-a716-446655440000"
```

### Download PDF

```bash
curl "http://localhost:8000/api/download-pdf/550e8400-e29b-41d4-a716-446655440000" \
  --output tutorial.pdf
```

## 👤 User Management API

### Register User

```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "johndoe",
    "password": "securepassword123"
  }'
```

### Login

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -F "username=johndoe" \
  -F "password=securepassword123"
```

### Get User Profile

```bash
curl "http://localhost:8000/api/user/profile" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Get User History

```bash
curl "http://localhost:8000/api/user/history?page=1&size=10" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Get User Statistics

```bash
curl "http://localhost:8000/api/user/stats" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

For complete API documentation, see [User Management API Documentation](docs/issue-9-user-management.md).

## 👮 Admin Panel API

The backend provides restricted endpoints for system administration:

- **GET /api/admin/users** - List all users
- **GET /api/admin/metrics** - System-wide usage statistics (DAU, success rates)
- **GET /api/admin/errors** - Retrieve system error logs
- **GET /api/admin/queue-status** - Real-time job queue monitoring
- **GET /api/admin/health** - System health check

Admin privileges (`is_superuser=True`) are required. See [Admin Panel Documentation](docs/issue-20-admin-dashboard.md).

### 🔑 Creating a Superuser

To access the admin panel, you need to create a superuser account. We provide a helper script for this:

#### Option 1: Docker (Recommended)

```bash
docker-compose exec backend python scripts/create_superuser.py
```

#### Option 2: Local Python

```bash
# Ensure your virtual environment is active
python scripts/create_superuser.py
```

The script will prompt you for an Email, Username, and Password. The created user will be automatically verified and granted admin privileges.

## 🎬 Video Processing API

For complete API documentation, see [Video Processing API Documentation](docs/issue-9-video-processing-api.md).

## 🔧 Configuration

Configuration is managed in `core/config.py`. Key settings:

```python
# AI Models
WHISPER_MODEL = "base"          # Whisper model size
GPT_MODEL = "gpt-4o-mini"       # OpenAI model

# Processing
FRAME_INTERVAL = 10             # Extract frame every N seconds
MAX_CANDIDATE_FRAMES = 8        # Max frames to analyze per step

# PDF
PDF_PAGE_SIZE = "A4"
PDF_DPI = 300

# Logging
LOG_LEVEL = "INFO"              # Default log level
LOG_ROTATION_SIZE = "10MB"      # Rotate, keep 5 backups
LOG_FORMAT = "JSON"             # Structured JSON output

# Email (Brevo)
MAIL_USERNAME = "..."           # SMTP Username
MAIL_SERVER = "smtp-relay.brevo.com"
MAIL_PORT = 587
```

## 📚 Documentation

### Comprehensive Guides

- **[Setup Guide](guide/setup-guide.md)** - Complete installation and configuration for all platforms
- **[API Reference](guide/api-reference.md)** - Detailed documentation for all 25+ endpoints
- **[Database Schema](guide/database-schema.md)** - Database structure, relationships, and indexes
- **[Performance Benchmarks](guide/performance-benchmarks.md)** - Performance metrics and optimization strategies

### Interactive API Docs

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Issue-Specific Documentation

- [JWT Authentication](docs/issue-7-jwt-authentication.md) - Authentication system implementation
- [User Management](docs/issue-9-user-management.md) - User API endpoints
- [Rate Limiting & Quotas](docs/issue-13-rate_limiting.md) - Rate limiting system
- [Database Optimization](docs/issue-17-database-optimization.md) - Query optimization results
- [Admin Dashboard](docs/issue-20-admin-dashboard.md) - Admin API endpoints
- [API Documentation & Performance](docs/issue-18-api-documentation-performance.md) - Documentation and optimization
- [Security Audit & Hardening](docs/issue-19-security-audit.md) - Comprehensive security implementation and audit details
- [Load Testing & Performance](docs/issue-21-load-testing-report.md) - Performance benchmarks and stress test report (100 concurrent users)
- [Email Verification & Password Recovery](docs/issue-23-email-verification.md) - Email verification and password recovery implementation
- [Deployment Guide](guide/deployment-guide.md) - Production verification and setup instructions
- [Deployment Setup Report](docs/issue-22-deployment-setup.md) - Verified deployment scripts and configuration report
- [Docker Permissions Fix](docs/issue-27-docker-permissions-fix.md) - Docker volume permissions and cross-platform compatibility

### Performance Metrics

| Metric | Value |
| --- | --- |
| Database Query Time | 5ms (avg) - 3x faster |
| API Response Time | <50ms (avg) |
| Request Throughput | 236 req/s |
| Response Compression | 60-80% size reduction (GZip) |
| Connection Pooling | 10 base + 20 overflow |
| Test Coverage | >80% |

## 🧪 Testing

```bash
# Run all tests (Unit + Integration)
python run_tests.py

# Run unit tests only
python run_tests.py --type unit

# Run integration tests only
python run_tests.py --type integration

# Run with coverage report (>80% coverage)
python run_tests.py --cov
```
