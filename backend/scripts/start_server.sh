#!/bin/bash

# Exit on error
set -e

# Logging function
log_info() {
    echo "[INFO] $(date '+%Y-%m-%d %H:%M:%S') - $1"
}

log_error() {
    echo "[ERROR] $(date '+%Y-%m-%d %H:%M:%S') - $1" >&2
}

# Set project root
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
PROJECT_ROOT="$SCRIPT_DIR/.."
cd "$PROJECT_ROOT"

# Check for .env file
if [ ! -f ".env" ]; then
    log_error "Configuration file .env not found!"
    log_info "Please copy .env.production.example to .env and configure it."
    exit 1
fi

# Activate virtual environment if it exists
if [ -f "venv/bin/activate" ]; then
    log_info "Activating virtual environment..."
    source venv/bin/activate
else
    log_info "Virtual environment not found. Using system Python..."
fi

# Validate Python version
if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
    log_error "Python is not installed. Please install Python 3.10+."
    exit 1
fi

# Configuration defaults with validation
HOST=${HOST:-"0.0.0.0"}
PORT=${PORT:-8000}
WORKERS=${WORKERS:-4}

# Run Database Migrations before starting
if [ -f "backend/scripts/init_db.py" ]; then
    log_info "Checking database and running migrations..."
    python backend/scripts/init_db.py || {
        log_error "Database initialization failed."
        exit 1
    }
elif [ -f "scripts/init_db.py" ]; then
    log_info "Checking database and running migrations..."
    python scripts/init_db.py || {
        log_error "Database initialization failed."
        exit 1
    }
else
    log_error "Database initialization script not found."
fi

# Run Uvicorn with production settings
log_info "Starting Vid2Doc Backend on port $PORT with $WORKERS workers..."
exec python -m uvicorn main:app \
    --host "$HOST" \
    --port "$PORT" \
    --workers "$WORKERS" \
    --proxy-headers \
    --forwarded-allow-ips "*" \
    --log-level "${LOG_LEVEL:-info}"
