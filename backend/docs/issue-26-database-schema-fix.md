# Issue #26: Database Schema Migration Fix

## Status: Completed

## Overview

Fixed a critical database schema mismatch error where the `User` model defined a `referral_source` column, but no Alembic migration existed to create it in the database. This caused the application to crash with "column users.referral_source does not exist" errors during user registration and any User table queries.

## Root Cause

**Schema Drift**: The `referral_source` field was added to the `User` model (`backend/models/user.py` line 45) but no corresponding migration was created, causing the code and database to become out of sync.

## Changes Implemented

### 1. Created Missing Migration

**File**: `backend/alembic/versions/a1b2c3d4e5f6_add_referral_source_column.py`

- Adds `referral_source` column to `users` table as `VARCHAR(255)`, nullable
- Includes proper upgrade and downgrade functions
- Initially created with dependency on `f0b8580a6672`, but corrected to depend on `51aeaea950bb` to resolve migration chain conflict

### 2. Enhanced Documentation

**File**: `README.Docker.md`

- Added prominent ⚠️ warning in Quick Start section emphasizing migrations are REQUIRED
- Added verification commands to check migration status
- Created new "Database Schema Errors" troubleshooting section
- Provided clear fix commands for "column does not exist" errors

## Issues Encountered

### Migration Chain Conflict

Initial migration attempt resulted in "Multiple head revisions" error:

- Two heads existed: `51aeaea950bb` and `a1b2c3d4e5f6`
- Root cause: Migration dependency pointed to wrong parent (`f0b8580a6672` instead of `51aeaea950bb`)
- **Resolution**: Updated `down_revision` in migration file from `f0b8580a6672` to `51aeaea950bb`

## Verification

### Database Schema Verification

```bash
$ docker-compose exec postgres psql -U postgres -d vid2doc_dev -c "\d users"
# Confirmed: referral_source | character varying(255)
```

### Migration Status

```bash
$ docker-compose exec backend alembic current
a1b2c3d4e5f6 (head)
```

### Application Testing

- User registration no longer fails with "column does not exist" error
- Backend logs confirm SQL queries include `referral_source` column
- Application functions normally after running `alembic upgrade head`

## Prevention

To prevent similar issues in the future:

1. **Always create migrations when modifying models**:

   ```bash
   docker-compose exec backend alembic revision --autogenerate -m "description"
   ```

2. **Review auto-generated migrations** to ensure they match model changes

3. **Test migrations locally** before committing to version control

4. **Run `alembic check`** before deploying to catch schema drift issues

## Files Modified

- `backend/alembic/versions/a1b2c3d4e5f6_add_referral_source_column.py` (new)
- `README.Docker.md` (enhanced with migration warnings and troubleshooting)
- `backend/docs/issue-26-database-schema-fix.md` (this document)
