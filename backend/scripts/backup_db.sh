#!/bin/bash

# Configuration
BACKUP_DIR="${BACKUP_DIR:-../backups}"
RETENTION_DAYS=${RETENTION_DAYS:-7}
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")

# Load environment variables if .env exists
if [ -f ../.env ]; then
    export $(grep -v '^#' ../.env | xargs)
fi

# Ensure backup directory exists
mkdir -p "$BACKUP_DIR"

# Database connection details (fallback to defaults if env vars not set)
DB_HOST=${DB_HOST:-"localhost"}
DB_PORT=${DB_PORT:-"5432"}
DB_USER=${DB_USER:-"postgres"}
DB_NAME=${DB_NAME:-"vid2doc"}

# Create backup
BACKUP_FILE="$BACKUP_DIR/vid2doc_backup_$TIMESTAMP.sql"

echo "[INFO] Starting backup for database '$DB_NAME'..."
if PGPASSWORD="$DB_PASSWORD" pg_dump -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" "$DB_NAME" > "$BACKUP_FILE"; then
    echo "[INFO] Backup created successfully: $BACKUP_FILE"
    
    # Compress backup
    gzip "$BACKUP_FILE"
    echo "[INFO] Backup compressed: $BACKUP_FILE.gz"
    
    # Cleanup old backups
    echo "[INFO] Cleaning up backups older than $RETENTION_DAYS days..."
    find "$BACKUP_DIR" -name "vid2doc_backup_*.sql.gz" -mtime +$RETENTION_DAYS -delete
    
    # Optional: S3 Upload Hook
    # if [ -n "$S3_BUCKET" ]; then
    #     aws s3 cp "$BACKUP_FILE.gz" "s3://$S3_BUCKET/"
    # fi
    
else
    echo "[ERROR] Backup failed!"
    rm -f "$BACKUP_FILE"
    exit 1
fi
