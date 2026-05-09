# Issue #27: Docker Volume Permissions Fix

## Problem Description

The Vid2Doc application was experiencing permission errors when attempting to create job directories on certain machines (specifically the team leader's device). The error manifested as:

```errorno
[Errno 13] Permission denied: '/app/jobs/<job-id>'
```

### Symptoms

- Application worked perfectly on the developer's machine
- Failed consistently on the team leader's machine
- Jobs would be created in the database but fail immediately during processing
- Error occurred when trying to create job directories

### Root Cause

The issue was caused by Docker volume permission mismatches between host and container:

1. **Docker Configuration**: The `Dockerfile` created a non-root user (`appuser`) with UID 1000
2. **Volume Mounting**: `docker-compose.yml` mounted host directory `./backend/jobs` to container `/app/jobs`
3. **Permission Mismatch**: On different machines, the host directory could be owned by a different user/group than UID 1000
4. **Write Failure**: Container user couldn't write to the mounted volume due to permission mismatch

This is a common Docker problem when using bind mounts (host directory mounts) across different development machines with different user configurations.

## Solution

The fix involved three coordinated changes:

### 1. Created Entrypoint Script

**File**: `backend/docker-entrypoint.sh`

Created a bash script that runs before the main application starts, ensuring:

- Required directories (`/app/jobs`, `/app/logs`) exist
- Directories are writable by the container user
- Graceful fallback if permissions can't be fixed
- Clear feedback via console logs

```bash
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
    chmod -R u+w /app/jobs 2>/dev/null || echo "  Could not fix permissions, but will try to continue..."
fi

# Similar check for logs
if [ -w /app/logs ]; then
    echo "✓ /app/logs is writable"
else
    echo "⚠ Warning: /app/logs is not writable, attempting to fix..."
    chmod -R u+w /app/logs 2>/dev/null || echo "  Could not fix permissions, but will try to continue..."
fi

echo "Starting application..."
# Execute the CMD from Dockerfile
exec "$@"
```

### 2. Updated Dockerfile

**File**: `backend/Dockerfile`

Modified the Dockerfile to:

- Copy the entrypoint script as part of the main COPY operation
- Make the script executable
- Set it as the container's ENTRYPOINT

**Changes**:

```dockerfile
# Copy application code
COPY . .

# Make entrypoint script executable
RUN chmod +x /app/docker-entrypoint.sh

# Create necessary directories
RUN mkdir -p /app/jobs /app/logs

# Create non-root user for security
RUN useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app

# Switch to non-root user
USER appuser

# Set entrypoint
ENTRYPOINT ["/app/docker-entrypoint.sh"]
```

### 3. Switched to Docker Named Volumes

**File**: `docker-compose.yml`

**The Key Fix**: Instead of mounting host directories (bind mounts), we now use Docker-managed named volumes:

**Before**:

```yaml
volumes:
  # Mount jobs directory for persistent storage
  - ./backend/jobs:/app/jobs
  # Mount logs directory
  - ./backend/logs:/app/logs
  - ./backend:/app
```

**After**:

```yaml
volumes:
  # Use Docker named volumes for persistent storage (avoids permission issues)
  - jobs_data:/app/jobs
  - logs_data:/app/logs
  # Development only: Mount code to allow live updates
  # Comment this out in production
  - ./backend:/app
```

And added volume declarations:

```yaml
volumes:
  postgres_data:
    driver: local
  jobs_data:
    driver: local
  logs_data:
    driver: local
```

## Why Named Volumes Solve the Problem

Docker named volumes are managed entirely by Docker and:

- Are created with correct permissions automatically
- Work consistently across all machines (Windows, Mac, Linux)
- Don't depend on host filesystem permissions
- Are still persistent (survive container restarts)
- Can be backed up using `docker volume` commands

## Verification

### Test Results

After implementing the fix:

1. **Container Build**: ✅ Successful

   ```bash
   docker-compose build --no-cache backend
   ```

2. **Container Startup**: ✅ Successful with clear feedback

   ```startup
   Starting Vid2Doc Backend...
   Checking directories...
   ✓ /app/jobs is writable
   ✓ /app/logs is writable
   Starting application...
   ```

3. **Directory Permissions**: ✅ Correct ownership

   ```bash
   $ docker-compose exec backend ls -la /app/jobs
   drwxr-xr-x 4 appuser appuser 4096 ... /app/jobs
   ```

### Testing on Team Leader's Machine

**Instructions for Team Leader**:

1. Pull the latest code with the fix
2. Clean up existing containers and volumes:

   ```bash
   docker-compose down -v
   docker system prune -f
   ```

3. Rebuild and start services:

   ```bash
   docker-compose build --no-cache backend
   docker-compose up -d
   ```

4. Check logs to verify startup:

   ```bash
   docker-compose logs backend
   ```

   Look for the "✓ /app/jobs is writable" message
5. Test creating a tutorial through the web interface

**Expected Result**: Tutorial generation should work without any permission errors.

## What About Accessing Job Files?

With named volumes, job files are still accessible:

1. **View files inside container**:

   ```bash
   docker-compose exec backend ls -la /app/jobs
   ```

2. **Copy files from volume to host** (if needed):

   ```bash
   docker cp vid2doc-backend:/app/jobs ./local-jobs-backup
   ```

3. **Inspect volume location**:

   ```bash
   docker volume inspect projectv2t_jobs_data
   ```

## Trade-offs

### Benefits

- ✅ Works consistently across all development machines
- ✅ Proper permissions automatically
- ✅ Better security (no host filesystem exposure)
- ✅ True containerization (independent of host)

### Considerations

- ⚠️ Can't directly browse job files in your file explorer (use `docker exec` or `docker cp`)
- ⚠️ Volumes are Docker-managed (use `docker volume` commands for backup/inspection)

For production deployment, named volumes are actually the recommended approach.

## Alternative Solutions Considered

1. **Configurable UID/GID**: Allow building with custom UID/GID to match host - rejected as too complex for team
2. **Run as root**: Security risk - rejected
3. **Permission fixing in startup**: Implemented as part of entrypoint script (defensive layer)
4. **Using bind mounts with chmod**: Unreliable across different host OSes - rejected

## Files Changed

1. `backend/docker-entrypoint.sh` - **NEW**: Entrypoint script for permission handling
2. `backend/Dockerfile` - **MODIFIED**: Added entrypoint configuration  
3. `docker-compose.yml` - **MODIFIED**: Changed to named volumes

## Related Issues

None

## References

- [Docker Volumes Documentation](https://docs.docker.com/storage/volumes/)
- [Docker User Namespace Remapping](https://docs.docker.com/engine/security/userns-remap/)
- [Best Practices for Docker File Permissions](https://docs.docker.com/develop/develop-images/dockerfile_best-practices/)
