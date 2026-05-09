#!/bin/bash
set -e

echo "Starting Vid2Doc Backend..."

# Ensure required directories exist with proper permissions
echo "Checking directories..."
mkdir -p /app/jobs /app/logs

# Fix permissions if needed (in case of volume mounts)
if [ -w /app/jobs ]; then
    echo "✓ /app/jobs is writable"
else
    echo "⚠ Warning: /app/jobs is not writable, attempting to fix..."
    # Try to fix if we have permission, otherwise warn and continue
    chmod -R u+w /app/jobs 2>/dev/null || echo "  Could not fix permissions, but will try to continue..."
fi

if [ -w /app/logs ]; then
    echo "✓ /app/logs is writable"
else
    echo "⚠ Warning: /app/logs is not writable, attempting to fix..."
    chmod -R u+w /app/logs 2>/dev/null || echo "  Could not fix permissions, but will try to continue..."
fi

echo "Running database migrations..."
alembic upgrade head

echo "Starting application..."
# Execute the CMD from Dockerfile (passed as arguments to this script)
exec "$@"
