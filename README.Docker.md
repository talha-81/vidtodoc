# Docker Deployment Guide for Vid2Doc

Complete guide for running Vid2Doc using Docker and Docker Compose.

## 📋 Prerequisites

- **Docker**: Version 20.10 or higher
- **Docker Compose**: Version 2.0 or higher
- **Required API Keys**:
  - OpenAI API key (for AI transcription and processing)
  - SMTP credentials (for email verification)

### Verify Installation

```bash
docker --version
docker-compose --version
```

## 🚀 Quick Start

### 1. Configure Environment Variables

Copy the template and add your credentials:

```bash
cp .env.docker .env
```

Edit `.env` and add your actual values:

```env
# REQUIRED: Add your OpenAI API key
OPENAI_API_KEY=sk-your-actual-key-here

# REQUIRED: Add your SMTP credentials
MAIL_USERNAME=your_smtp_username
MAIL_PASSWORD=your_smtp_password
MAIL_FROM=your_email@example.com
MAIL_SERVER=smtp.example.com


### 2. Build and Start Services

```bash
# Build all Docker images
docker-compose build

# Start all services in detached mode
docker-compose up -d
```

This will start:

- **PostgreSQL** database on port `5432`
- **Backend API** on port `8000`
- **Frontend** on port `3000`

### 3. Automatic Database Migrations

The backend container is configured to **automatically run database migrations** on startup. This ensures your database always has the latest schema and model definitions (including the new `GPT-4o Mini`).

You can verify migrations ran successfully by checking the logs:

```bash
docker-compose logs backend | grep "Running database migrations"
```

### 4. Access the Application

- **Frontend**: <http://localhost:3000>
- **Backend API**: <http://localhost:8000>
- **API Documentation**: <http://localhost:8000/docs>
- **Backend Health**: <http://localhost:8000/health>

## 📦 Service Details

### PostgreSQL Database

- **Image**: postgres:16-alpine
- **Port**: 5432
- **Database**: vid2doc_dev
- **Data Persistence**: Docker volume `postgres_data`

### Backend (FastAPI)

- **Port**: 8000
- **Configuration**:
  - **Token Limit**: Configured to `4096` tokens for full-length tutorials.
  - **Model**: Defaults to `gpt-4o-mini` (Cost-efficient & Fast).
- **Features**:
  - FFmpeg for video processing
  - wkhtmltopdf for PDF generation
  - OpenAI Whisper for transcription
  - JWT authentication
  - Email verification
- **Data Storage** (Docker Named Volumes):
  - `jobs_data` → `/app/jobs` - Processed videos and PDFs
  - `logs_data` → `/app/logs` - Application logs

### Frontend (React + Nginx)

- **Port**: 3000 (mapped from container port 80)
- **Features**:
  - Production-optimized build
  - Gzip compression
  - SPA routing support
  - **API Connection**: Reads `VITE_API_URL` build argument (default: `http://localhost:8000/api`)

## 🛠️ Common Commands

### Service Management

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# Restart a specific service
docker-compose restart backend

# View service status
docker-compose ps

# View logs
docker-compose logs -f

# View logs for specific service
docker-compose logs -f backend
```

### Database Operations

```bash
# Access PostgreSQL CLI
docker-compose exec postgres psql -U postgres -d vid2doc_dev

# Run migrations manually (if needed)
docker-compose exec backend alembic upgrade head

# Check current migration version
docker-compose exec backend alembic current
```

### Backend Shell Access

```bash
# Access backend container shell
docker-compose exec backend bash

# Run Python commands
docker-compose exec backend python -c "from core.database import engine; print('DB connected')"

# Run tests
docker-compose exec backend pytest
```

### 🔑 Creating a Superuser

To access the admin panel at `/api/admin/...`, you need a superuser account.

```bash
# Run the interactive creation script inside the container
docker-compose exec backend python scripts/create_superuser.py
```

The script will prompt you for an Email, Username, and Password.

### Rebuild Services

```bash
# Rebuild all services
docker-compose build

# Rebuild specific service
docker-compose build backend

# Rebuild without cache
docker-compose build --no-cache
```

## 🔍 Troubleshooting

### Windows "exec user process caused: no such file or directory"

If you see this error in backend logs:
`exec /app/docker-entrypoint.sh: no such file or directory`

It means `docker-entrypoint.sh` has Windows line endings (CRLF). We have added a fix in the Dockerfile to strip these automatically, but ensure your git config is correct:

```bash
git config --global core.autocrlf input
```

### Services Won't Start

**Check logs**:

```bash
docker-compose logs
```

**Common issues**:

1. Port already in use - modify ports in `docker-compose.yml`
2. Missing environment variables - check `.env` file
3. Insufficient resources - allocate more memory to Docker

### Database Connection Errors

**Verify PostgreSQL is healthy**:

```bash
docker-compose ps postgres
```

### Database Schema Errors / Missing Models

If you don't see `GPT-4o Mini` in the settings, the migration might not have run on an existing volume. Force it manually:

```bash
docker-compose exec backend alembic upgrade head
```

### Accessing Job Files and Logs

Since the application uses **Docker named volumes** for data storage (to avoid permission issues across different machines), job files are not directly visible in your project folder. Here's how to access them:

**View files inside container**:

```bash
# List all jobs
docker-compose exec backend ls -la /app/jobs

# View logs
docker-compose exec backend ls -la /app/logs
```

**Copy files from container to your computer**:

```bash
# Copy entire jobs directory
docker cp vid2doc-backend:/app/jobs ./local-jobs-backup
```

**Volume information**:

```bash
# List all volumes
docker volume ls
```

**Why named volumes?**

- ✅ Works consistently across Windows, Mac, and Linux
- ✅ No permission issues between different machines
- ✅ Better security and isolation
- ✅ Docker best practice for production

See [Issue #27 Documentation](backend/docs/issue-27-docker-permissions-fix.md) for more details.

## 🧹 Cleanup

### Remove Containers and Networks

```bash
docker-compose down
```

### Remove Containers, Networks, and Volumes

```bash
docker-compose down -v
```

**⚠️ Warning**: This deletes all database data!

### Remove Images

```bash
docker-compose down --rmi all
```
