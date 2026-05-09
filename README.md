# 🎥 Vid2Doc: YouTube to Step-by-Step Tutorial Converter

Vid2Doc is an intelligent tool that automatically converts YouTube videos into structured, step-by-step PDF tutorials. It uses AI to transcribe audio, analyze video frames, and generate comprehensive guides with screenshots.

## ✨ Features

- **📺 YouTube Integration**: Simply paste a YouTube URL to start processing.
- **🎙️ AI Transcription**: Uses OpenAI's **Whisper** model for accurate audio transcription.
- **🧠 Smart Structuring**: Uses **GPT-4o-mini** to organize content into logical steps with detailed explanations.
- **🖼️ Intelligent Frame Selection**: Automatically extracts and selects the most relevant video frames for each step using AI vision.
- **🔑 Bring Your Own Key (BYOK)**: Users can provide their own OpenRouter API key to bypass quotas and access premium models (Claude 3.5, Gemini 3.0, GPT-4o, GPT4o-mini).
- **📄 PDF Generation**: Exports the final tutorial as a professionally formatted PDF file with clickable video timestamps.
- **🔐 User Authentication**: Secure JWT-based authentication with refresh token support.
- **✉️ Secure Email Verification**: Anti-spam account verification with Brevo SMTP integration.
- **🔑 Password Recovery**: Secure, token-based password reset and recovery flow.
- **📊 Visual Analytics**: Custom dashboard with usage trends, activity distribution, and credit-based quota tracking.
- **💳 Credit System**: Usage tracked via credits (40 credits per video) for clearer resource management.
- **⬆️ Plan Upgrades**: In-app plan upgrade system with Free (200 credits) and Pro (4,000 credits) tiers.
- **📜 History Page**: Dedicated page for viewing all conversion history with search and filtering.

- **🔔 Smart Notifications**: Real-time feedback via themed toast notifications for all user actions.
- **👤 User Management**: Profile management and statistics tracking for authenticated users.
- **🛡️ Rate Limiting & Quotas**: Tier-based API rate limiting and monthly usage quotas (Free: 5, Pro: 100 videos/month).
- **🗑️ Job Management**: Delete jobs with automatic quota refunds for failed processes.
- **🗄️ Database Integration**: Structured data storage using PostgreSQL and SQLAlchemy.
- **⚡ Modern UI**: Built with **React 18**, **Vite**, and **Tailwind CSS** with route-based code splitting for maximum performance.
- **🎨 Midnight Emerald Theme**: A sophisticated, technical aesthetic featuring deep slates (`#0f172a`), emerald accents (`#10b981`), and a robust dark mode.
- **🔄 Real-time Processing**: Track video conversion milestones (transcribing, frame selection, guide generation) with interactive progress indicators.
- **📖 Interactive Tutorials**: View generated guides with step-by-step navigation, clickable timestamps, and embedded video frames.
- **🚀 Robust Backend**: Powered by **FastAPI** for efficient asynchronous processing.
- **📝 Structured Logging**: Comprehensive JSON logging with request tracing (Correlation IDs) and log rotation for production-ready observability.
- **🚀 High Performance**: Optimized database queries (3x faster), connection pooling, and GZip compression capable of handling 230+ requests/second with sub-50ms API response times.

## 🛠️ Tech Stack

- **Frontend**: React 18, Vite, Tailwind CSS, Recharts, React Toastify, Lucide React
- **Backend**: FastAPI, Uvicorn, SQLAlchemy, Python JSON Logger

- **AI/ML**:
  - OpenAI GPT-4o-mini (Content Structuring)
  - OpenAI Whisper (Transcription)
  - PyTorch (Model Inference)
- **Video Processing**: yt-dlp, OpenCV
- **PDF Generation**: pdfkit, wkhtmltopdf

## 📋 Prerequisites

- Node.js 18+ and npm
- Python 3.10 or higher
- PostgreSQL 13+
- [wkhtmltopdf](https://wkhtmltopdf.org/downloads.html) installed and added to system PATH
- OpenAI API Key
- `ENCRYPTION_KEY` (Optional but recommended for production security)

## 🐳 Docker Quick Start

1. **Clone and Configure**:

   ```bash
   git clone <repository-url>
   cd Vid2Doc
   cp .env.example .env
   # Edit .env with your API Keys
   ```

2. **Run**:

   ```bash
   docker-compose up --build
   ```

   The app will be available at `http://localhost:3000`.

   (Database migrations are run automatically on startup).

   **Note**: Job files and logs are stored in Docker named volumes for cross-platform compatibility. To access them, use:

   ```bash
   # View job files
   docker-compose exec backend ls -la /app/jobs
   
   # Copy files to your machine
   docker cp vid2doc-backend:/app/jobs ./local-backup
   ```

   See [Docker Volumes Documentation](backend/docs/issue-27-docker-permissions-fix.md) for details.

3. **Create Admin User** (Optional):

   ```bash
   docker-compose exec backend python scripts/create_superuser.py
   ```

## 📚 Documentation

Comprehensive guides and references are available:

- **[Setup Guide](backend/guide/setup-guide.md)** - Complete installation and configuration instructions
- **[API Reference](backend/guide/api-reference.md)** - Detailed API endpoint documentation with examples
- **[Database Schema](backend/guide/database-schema.md)** - Database structure, relationships, and indexes
- **[Performance Benchmarks](backend/guide/performance-benchmarks.md)** - Performance metrics and optimization strategies
- **[Security Audit](backend/docs/issue-19-security-audit.md)** - Security implementation and audit details
- **[Load Test Report](backend/docs/issue-21-load-testing-report.md)** - Performance/Stress test results
- **[Email Verification Guide](backend/docs/issue-23-email-verification.md)** - Email verification implementation details
- **[Deployment Guide](backend/guide/deployment-guide.md)** - Production setup instructions
- **[Deployment Setup Report](backend/docs/issue-22-deployment-setup.md)** - Verified deployment scripts report
- **[Backend Enhancements](backend/docs/issue-24-backend-enhancements.md)** - Job Deletion, Quota Refunds, and Rate Limiting docs
- **[Docker Permissions Fix](backend/docs/issue-27-docker-permissions-fix.md)** - Docker volumes and cross-platform compatibility
- **[AI Configuration Setting](backend/docs/issue-28-ai-configuration-setting.md)** - OpenRouter integration, strict timeouts, and UI enhancements
- **[Theme Fixes Report](frontend/docs/issue-23-theme-fixes.md)** - Documentation for Theme Inconsistency Resolutions.

### Quick Links

- **API Documentation (Interactive)**: `http://localhost:8000/docs` (Swagger UI)
- **API Documentation (Alternative)**: `http://localhost:8000/redoc` (ReDoc)
- **Backend Documentation**: See [backend/docs/](backend/docs/) for issue-specific implementation docs
- **Frontend Documentation**: See [frontend/docs/](frontend/docs/) for Dev Docs and [frontend/guide/](frontend/guide/) for User Guides.

## 🚀 Installation

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd Vid2Doc
   ```

2. **Backend Setup**

   ```bash
   cd backend
   python -m venv venv
   # Windows: .\venv\Scripts\activate | Linux/Mac: source venv/bin/activate
   pip install -r backend_requirements.txt
   alembic upgrade head
   ```

3. **Frontend Setup**

   ```bash
   cd ../frontend
   npm install
   ```

4. **Environment Variables**
   - Create `.env` in the **project root** (copy from `.env.example`).
   - Create `frontend/.env` (set `VITE_API_URL=http://localhost:8000/api` and optionally `VITE_USE_MOCK=true`)

## 🔌 Integration Setup

The frontend and backend are configured to communicate via HTTP/REST APIs.

1. **Backend Port**: Must run on port `8000` (default).
    - Verify with: `http://localhost:8000/docs`
2. **Frontend API URL**: configured in `frontend/.env`:
    - `VITE_API_URL=http://localhost:8000/api`
3. **CORS**: Backend allows origins by default in development.
    - No manual CORS configuration needed for localhost.
4. **Verification**:
    - Start both servers.
    - Open frontend -> Login page.
    - Network tab should show valid requests to `http://localhost:8000/api/...`

5. **Start Backend**

   ```bash
   cd backend
   python main.py
   ```

6. **Start Frontend**

   ```bash
   cd frontend
   npm run dev
   ```

   The app will be available at `http://localhost:5173`.

## User Management API

The backend provides REST API endpoints for user profile management and statistics:

- **GET /api/user/profile** - Retrieve authenticated user's profile
- **PUT /api/user/profile** - Update user profile (email, username)
- **POST /api/user/upgrade** - Upgrade user tier (free/pro)
- **GET /api/user/analytics** - Get analytics data (quotas, trends, activity)
- **GET /api/user/history** - Retrieve user's processing history (paginated)
- **GET /api/user/stats** - Get user statistics (jobs processed, video duration, account age)

All endpoints require JWT authentication. See [User Management API Documentation](backend/docs/issue-9-user-management.md) for detailed usage examples.

## 👮 Admin Panel API

Restricted endpoints for system monitoring and administration:

- **GET /api/admin/metrics** - System stats (DAU, Jobs) & queue health
- **GET /api/admin/errors** - System error logs
- **GET /api/admin/users** - User management
- **GET /api/admin/health** - Backend health status

Requires superuser privileges. See [Admin Panel Documentation](backend/docs/issue-20-admin-dashboard.md).

## 🎬 Video Processing API

The backend provides endpoints to process YouTube videos into structured tutorials:

- **POST /api/process** - Create video processing job
- **GET /api/status/{job_id}** - Get job status and progress
- **GET /api/tutorial-data/{job_id}** - Retrieve tutorial JSON data
- **GET /api/download-pdf/{job_id}** - Download tutorial PDF

See [Video Processing API Documentation](backend/docs/issue-9-video-processing-api.md) for complete guide.

## 🧪 Testing

### Automated Endpoint Testing

Run comprehensive endpoint tests to verify all backend functionality:

```bash
cd backend

# Run full test suite with coverage
python run_tests.py --cov

# Run specific test type
python run_tests.py --type unit
python run_tests.py --type integration
```

### Frontend Testing (React)

The frontend uses Vitest for unit testing and Playwright for E2E testing across multiple browsers.

**Unit Test Coverage (Vitest)**:

- ✅ Component reliability (rendering, logic, state transitions)
- ✅ 18/18 tests passing

**E2E Test Coverage (Playwright)**:

- ✅ Complete user journey: Register -> Login -> Dashboard -> Create
- ✅ Landing page and navigation flow
- ✅ 12/12 tests passing across Chromium, Firefox, and Webkit

For more details, see [Frontend Test Results](frontend/test-results.md).
