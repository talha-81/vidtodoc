# Setup Guide

Complete installation and configuration guide for Vid2Doc YouTube to Tutorial Converter.

## System Requirements

### Software Dependencies

- **Node.js**: 18.x or higher
- **Python**: 3.10 or higher
- **PostgreSQL**: 13 or higher
- **wkhtmltopdf**: Latest stable version
- **Git**: For cloning the repository

### Hardware Requirements (Recommended)

- **CPU**: 4+ cores
- **RAM**: 8GB minimum, 16GB recommended
- **Storage**: 20GB free space (for video processing and PDFs)
- **Internet**: Stable connection for downloading videos and accessing OpenAI API

---

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd project_v2t
```

### 2. Install PostgreSQL

#### Windows

1. Download PostgreSQL from [postgresql.org](https://www.postgresql.org/download/windows/)
2. Run the installer and follow the setup wizard
3. Remember the superuser password you set during installation
4. Add PostgreSQL to your PATH (usually `C:\Program Files\PostgreSQL\16\bin`)

#### macOS

```bash
brew install postgresql@16
brew services start postgresql@16
```

#### Linux (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### 3. Create Database

```bash
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE vid2doc;

# Create user (optional)
CREATE USER vid2doc_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE vid2doc TO vid2doc_user;

# Exit
\q
```

### 4. Install wkhtmltopdf

### For Windows

1. Download from [wkhtmltopdf.org/downloads.html](https://wkhtmltopdf.org/downloads.html)
2. Run the installer
3. Add to PATH: `C:\Program Files\wkhtmltopdf\bin`
4. Verify: `wkhtmltopdf --version`

#### For macOS

```bash
brew install wkhtmltopdf
```

#### FOr Linux (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install wkhtmltopdf
```

### 5. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
.\venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r backend_requirements.txt
```

### 6. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install
```

---

## Configuration

### Backend Environment Variables

Create `backend/.env` file:

```env
# Database Configuration
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/vid2doc

# Security
SECRET_KEY=your-secret-key-min-32-characters-long
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# OpenAI API
OPENAI_API_KEY=sk-your-openai-api-key-here

# Server Configuration
HOST=127.0.0.1
PORT=8000
DEBUG=True

# Paths
JOBS_DIR=jobs
LOGS_DIR=logs

# Rate Limiting
RATE_LIMIT_ENABLED=True

# CORS (for development)
ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

#### Generate SECRET_KEY

```python
# Run in Python
import secrets
print(secrets.token_urlsafe(32))
```

### Frontend Environment Variables

Create `frontend/.env` file:

```env
VITE_API_URL=http://localhost:8000/api
```

---

## Database Migration

Run Alembic migrations to create database tables:

```bash
cd backend

# Ensure virtual environment is activated
# Windows: .\venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

# Run migrations
alembic upgrade head
```

### Verify Tables

```bash
psql -U postgres -d vid2doc

# List tables
\dt

# Expected tables:
# - users
# - jobs
# - tutorials
# - tutorial_steps
# - refresh_tokens
# - token_blacklist

# Exit
\q
```

---

## Running the Application

### Development Mode

#### Start Backend

```bash
cd backend

# Activate virtual environment
# Windows:
.\venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Run server
python main.py
```

Backend will be available at:

- API: `http://localhost:8000/api`
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

#### Start Frontend

```bash
cd frontend

# Run development server
npm run dev
```

Frontend will be available at: `http://localhost:5173`

### Production Mode

#### Backend (with Gunicorn)

```bash
cd backend

# Install gunicorn
pip install gunicorn

# Run with workers
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

#### Frontend (Build and Serve)

```bash
cd frontend

# Build for production
npm run build

# Serve with a static server
npm install -g serve
serve -s dist -p 5173
```

---

## Creating an Admin User

### Method 1: Database Script

```bash
cd backend
python -c "
from core.database import SessionLocal
from models.user import User
from utils.security import get_password_hash

db = SessionLocal()
admin = User(
    username='admin',
    email='admin@example.com',
    hashed_password=get_password_hash('admin_password'),
    is_superuser=True,
    tier='pro',
    credits=4000,
    monthly_quota=100
)
db.add(admin)
db.commit()
print('Admin user created successfully')
db.close()
"
```

### Method 2: SQL Command

```sql
-- Connect to database
psql -U postgres -d vid2doc

-- Insert admin user (update the password hash)
INSERT INTO users (id, username, email, hashed_password, is_superuser, tier, credits, monthly_quota, is_active, created_at)
VALUES (
    gen_random_uuid(),
    'admin',
    'admin@example.com',
    '$2b$12$...',  -- Generate with bcrypt
    true,
    'pro',
    4000,
    100,
    true,
    NOW()
);
```

---

## Verification

### 1. Check Backend Health

```bash
curl http://localhost:8000/health
# Expected: {"status": "healthy"}
```

### 2. Check API Documentation

Open browser: `http://localhost:8000/docs`

### 3. Test Authentication

```bash
# Register a user
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","email":"test@example.com","password":"testpass123"}'

# Login
curl -X POST http://localhost:8000/api/auth/login \
  -d "username=test@example.com&password=testpass123"
```

### 4. Test Frontend

1. Open `http://localhost:5173`
2. Register a new account
3. Login
4. Navigate to Dashboard
5. Try processing a short YouTube video

---

## Troubleshooting

### Database Connection Errors

**Error**: `connection refused` or `could not connect to server`

**Solutions**:

1. Verify PostgreSQL is running:

   ```bash
   # Windows
   services.msc  # Look for PostgreSQL service
   
   # macOS
   brew services list
   
   # Linux
   sudo systemctl status postgresql
   ```

2. Check DATABASE_URL in `.env`
3. Verify database exists: `psql -U postgres -l`

### wkhtmltopdf Not Found

**Error**: `wkhtmltopdf: command not found`

**Solutions**:

1. Verify installation: `wkhtmltopdf --version`
2. Add to PATH (Windows):
   - System Properties → Environment Variables
   - Add `C:\Program Files\wkhtmltopdf\bin` to PATH
3. Restart terminal/IDE after PATH changes

### OpenAI API Errors

**Error**: `401 Unauthorized` or `OpenAI API key invalid`

**Solutions**:

1. Verify API key in `backend/.env`
2. Check key validity at [platform.openai.com](https://platform.openai.com/api-keys)
3. Ensure sufficient credits in OpenAI account

### CORS Errors

**Error**: `CORS policy: No 'Access-Control-Allow-Origin' header`

**Solutions**:

1. Verify `ALLOWED_ORIGINS` in `backend/.env`
2. Include frontend URL: `http://localhost:5173`
3. Restart backend server after changes

### Port Already in Use

**Error**: `Address already in use` or `Port 8000 is already allocated`

**Solutions**:

```bash
# Windows - Find and kill process
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux - Find and kill process
lsof -ti:8000 | xargs kill -9

# Or use a different port in backend/.env
PORT=8001
```

### Migration Errors

**Error**: `alembic.util.exc.CommandError: Can't locate revision identified by`

**Solutions**:

```bash
cd backend

# Reset migrations (CAUTION: Deletes all data)
alembic downgrade base
alembic upgrade head

# Or recreate database
dropdb -U postgres vid2doc
createdb -U postgres vid2doc
alembic upgrade head
```

### Virtual Environment Issues

**Error**: `python: command not found` or `pip: command not found`

**Solutions**:

1. Ensure virtual environment is activated
2. Windows: `.\venv\Scripts\activate`
3. macOS/Linux: `source venv/bin/activate`
4. Verify: `which python` should show venv path

---

## Optional: Running with Docker

### Docker Compose

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  db:
    image: postgres:16
    environment:
      POSTGRES_DB: vid2doc
      POSTGRES_PASSWORD: postgres
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://postgres:postgres@db:5432/vid2doc
      OPENAI_API_KEY: ${OPENAI_API_KEY}
    depends_on:
      - db
    volumes:
      - ./backend:/app

  frontend:
    build: ./frontend
    ports:
      - "5173:5173"
    volumes:
      - ./frontend:/app

volumes:
  postgres_data:
```

Run with:

```bash
docker-compose up
```

---

## Next Steps

1. ✅ Backend and Frontend running
2. ✅ Database configured and migrated
3. ✅ Test user registered
4. 📖 Read [API Reference](./api-reference.md) for endpoint details
5. 📊 Check [Database Schema](./database-schema.md) for data structure
6. ⚡ Review [Performance Benchmarks](./performance-benchmarks.md) for optimization tips

---

## Support

For issues or questions:

- Check [Troubleshooting](#troubleshooting) section
- Review error logs in `backend/logs/`
- Check browser console (F12) for frontend errors
- Review backend terminal output for API errors
