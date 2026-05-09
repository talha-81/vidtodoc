# Database Schema

Complete database schema documentation for Vid2Doc YouTube to Tutorial Converter.

## Overview

The application uses **PostgreSQL** as its primary database with **SQLAlchemy ORM** for data modeling and **Alembic** for migrations.

### Database Diagram

```diagram
┌─────────────┐
│    users    │──┐
└─────────────┘  │
       │         │
       │ 1:N     │ 1:N
       ▼         ▼
┌─────────────┐ ┌──────────────────┐
│    jobs     │ │ refresh_tokens   │
└─────────────┘ └──────────────────┘
       │ 1:1
       ▼
┌─────────────┐
│  tutorials  │
└─────────────┘
       │ 1:N
       ▼
┌────────────────┐
│ tutorial_steps │
└────────────────┘

 ┌─────────────────┐
 │ token_blacklist │
 └─────────────────┘
```

---

## Tables

### 1. users

Stores user account information for authentication and authorization.

**Table Name**: `users`

| Column | Type | Constraints | Description |
| --- | --- | --- | --- |
| `id` | UUID | PRIMARY KEY | Unique user identifier |
| `email` | VARCHAR(255) | UNIQUE, NOT NULL, INDEXED | User email address |
| `username` | VARCHAR(100) | UNIQUE, NOT NULL, INDEXED | User display name |
| `hashed_password` | VARCHAR(255) | NOT NULL | Bcrypt hashed password |
| `is_active` | BOOLEAN | NOT NULL, DEFAULT true | Account active status |
| `is_superuser` | BOOLEAN | NOT NULL, DEFAULT false | Admin privileges flag |
| `tier` | VARCHAR(20) | NOT NULL, DEFAULT 'free' | Subscription tier (free/pro) |
| `monthly_request_count` | INTEGER | NOT NULL, DEFAULT 0 | Videos processed this month |
| `last_quota_reset_date` | TIMESTAMP | NOT NULL | Last monthly reset date |
| `created_at` | TIMESTAMP | NOT NULL | Record creation timestamp |
| `updated_at` | TIMESTAMP | NOT NULL | Record last update timestamp |

**Indexes**:

- `ix_users_email` on (`email`)
- `ix_users_username` on (`username`)

**Relationships**:

- One-to-many with `jobs` (CASCADE DELETE)
- One-to-many with `refresh_tokens` (CASCADE DELETE)
- One-to-many with `usage_metrics` (CASCADE DELETE)

**Tier Configuration**:

| Tier | Credits | Monthly Quota | Cost per Video |
| --- | --- | --- | --- |
| `free` | 200 | 5 videos/month | 40 credits |
| `pro` | 4000 | 100 videos/month | 40 credits |

---

### 2. jobs

Tracks video processing jobs and their status.

**Table Name**: `jobs`

| Column | Type | Constraints | Description |
| --- | --- | --- | --- |
| `id` | UUID | PRIMARY KEY | Unique job identifier |
| `user_id` | UUID | FOREIGN KEY → users(id), INDEXED | Owner of the job (nullable) |
| `youtube_url` | VARCHAR(500) | NOT NULL | YouTube video URL |
| `status` | ENUM | NOT NULL, DEFAULT 'pending', INDEXED | Current job status |
| `progress` | INTEGER | NOT NULL, DEFAULT 0 | Progress percentage (0-100) |
| `message` | VARCHAR(500) | NULLABLE | Current status message |
| `error_message` | TEXT | NULLABLE | Error details if failed |
| `video_title` | VARCHAR(500) | NULLABLE | Extracted video title |
| `video_duration` | INTEGER | NULLABLE | Video duration in seconds |
| `completed_at` | TIMESTAMP | NULLABLE, INDEXED | Completion timestamp |
| `created_at` | TIMESTAMP | NOT NULL, INDEXED | Record creation timestamp |
| `updated_at` | TIMESTAMP | NOT NULL | Record last update timestamp |

**Status Enum Values**:

- `pending`: Job queued for processing
- `downloading`: Downloading video
- `processing`: Processing video (transcription/analysis)
- `completed`: Successfully completed
- `failed`: Failed with error

**Indexes**:

- `ix_jobs_user_id` on (`user_id`)
- `ix_jobs_status` on (`status`)
- `ix_jobs_created_at` on (`created_at`)
- `ix_jobs_completed_at` on (`completed_at`)
- `ix_jobs_user_id_status` on (`user_id`, `status`) - Composite
- `ix_jobs_user_id_created_at` on (`user_id`, `created_at`) - Composite

**Relationships**:

- Many-to-one with `users` (ON DELETE SET NULL)
- One-to-one with `tutorials` (CASCADE DELETE)
- One-to-many with `usage_metrics` (CASCADE DELETE)

**Foreign Keys**:

- `user_id` → `users.id` (SET NULL on delete)

---

### 3. tutorials

Stores generated tutorial content and metadata.

**Table Name**: `tutorials`

| Column | Type | Constraints | Description |
| --- | --- | --- | --- |
| `id` | UUID | PRIMARY KEY | Unique tutorial identifier |
| `job_id` | UUID | FOREIGN KEY → jobs(id), UNIQUE, NOT NULL, INDEXED | Associated job |
| `title` | VARCHAR(500) | NOT NULL, INDEXED | Tutorial title |
| `description` | TEXT | NULLABLE | Tutorial description |
| `transcript` | TEXT | NOT NULL | Full video transcript |
| `summary` | TEXT | NULLABLE | Tutorial summary |
| `html_path` | VARCHAR(500) | NOT NULL | Path to HTML file |
| `pdf_path` | VARCHAR(500) | NULLABLE | Path to PDF file |
| `total_steps` | INTEGER | NOT NULL, DEFAULT 0 | Number of tutorial steps |
| `created_at` | TIMESTAMP | NOT NULL, INDEXED | Record creation timestamp |
| `updated_at` | TIMESTAMP | NOT NULL | Record last update timestamp |

**Indexes**:

- `ix_tutorials_job_id` on (`job_id`)
- `ix_tutorials_created_at` on (`created_at`)
- `ix_tutorials_title` on (`title`)

**Relationships**:

- One-to-one with `jobs` (CASCADE DELETE)
- One-to-many with `tutorial_steps` (CASCADE DELETE)

**Foreign Keys**:

- `job_id` → `jobs.id` (CASCADE on delete)

---

### 4. tutorial_steps

Stores individual steps within a tutorial.

**Table Name**: `tutorial_steps`

| Column | Type | Constraints | Description |
| --- | --- | --- | --- |
| `id` | UUID | PRIMARY KEY | Unique step identifier |
| `tutorial_id` | UUID | FOREIGN KEY → tutorials(id), NOT NULL, INDEXED | Parent tutorial |
| `step_number` | INTEGER | NOT NULL | Step number (1-indexed) |
| `timestamp` | VARCHAR(20) | NOT NULL | Timestamp (HH:MM:SS) |
| `timestamp_seconds` | INTEGER | NOT NULL | Timestamp in seconds |
| `title` | VARCHAR(500) | NOT NULL | Step title |
| `description` | TEXT | NOT NULL | Step instructions |
| `image_path` | VARCHAR(500) | NULLABLE | Path to frame image |
| `created_at` | TIMESTAMP | NOT NULL | Record creation timestamp |
| `updated_at` | TIMESTAMP | NOT NULL | Record last update timestamp |

**Indexes**:

- `ix_tutorial_steps_tutorial_id` on (`tutorial_id`)
- `ix_tutorial_steps_tutorial_id_step_number` on (`tutorial_id`, `step_number`) - Composite

**Relationships**:

- Many-to-one with `tutorials` (CASCADE DELETE)

**Foreign Keys**:

- `tutorial_id` → `tutorials.id` (CASCADE on delete)

**Ordering**: Steps are ordered by `step_number` ASC

---

### 5. refresh_tokens

Stores refresh tokens for JWT authentication with token rotation support.

**Table Name**: `refresh_tokens`

| Column | Type | Constraints | Description |
| --- | --- | --- | --- |
| `id` | UUID | PRIMARY KEY | Unique token record identifier |
| `token_jti` | VARCHAR(255) | UNIQUE, NOT NULL, INDEXED | JWT ID (jti claim) |
| `user_id` | UUID | FOREIGN KEY → users(id), NOT NULL | Token owner |
| `expires_at` | TIMESTAMP | NOT NULL, INDEXED | Expiration timestamp |
| `is_revoked` | BOOLEAN | NOT NULL, DEFAULT false | Revocation status |
| `created_at` | TIMESTAMP | NOT NULL | Record creation timestamp |
| `updated_at` | TIMESTAMP | NOT NULL | Record last update timestamp |

**Indexes**:

- `ix_refresh_tokens_token_jti` on (`token_jti`)
- `ix_refresh_tokens_user_id_expires_at` on (`user_id`, `expires_at`) - Composite
- `ix_refresh_tokens_user_id_is_revoked` on (`user_id`, `is_revoked`) - Composite
- `ix_refresh_tokens_expires_at` on (`expires_at`)

**Relationships**:

- Many-to-one with `users` (CASCADE DELETE)

**Foreign Keys**:

- `user_id` → `users.id` (CASCADE on delete)

**Token Lifecycle**:

- Refresh tokens are valid for **7 days**
- Token rotation: New refresh token issued on each refresh request
- Old refresh tokens are revoked (`is_revoked = true`)

---

### 6. token_blacklist

Stores revoked/blacklisted JWT tokens before their natural expiration.

**Table Name**: `token_blacklist`

| Column | Type | Constraints | Description |
| --- | --- | --- | --- |
| `id` | UUID | PRIMARY KEY | Unique blacklist entry identifier |
| `token_jti` | VARCHAR(255) | UNIQUE, NOT NULL, INDEXED | JWT ID (jti claim) |
| `blacklisted_at` | TIMESTAMP | NOT NULL | When token was blacklisted |
| `expires_at` | TIMESTAMP | NOT NULL, INDEXED | Token's original expiration |
| `created_at` | TIMESTAMP | NOT NULL | Record creation timestamp |
| `updated_at` | TIMESTAMP | NOT NULL | Record last update timestamp |

**Indexes**:

- `ix_token_blacklist_token_jti` on (`token_jti`)
- `ix_token_blacklist_expires_at` on (`expires_at`)

**Purpose**:

- Invalidate tokens on logout
- Prevent reuse of compromised tokens
- Tokens are kept until expiration for security auditing

**Cleanup**: Expired tokens are periodically removed by background job

---

## Base Model Fields

All tables inherit from `BaseModel` which provides:

| Column | Type | Description |
| --- | --- | --- |
| `id` | UUID | Primary key (auto-generated) |
| `created_at` | TIMESTAMP | Record creation time (auto-set) |
| `updated_at` | TIMESTAMP | Last update time (auto-updated) |

---

## Database Relationships

### User → Jobs (One-to-Many)

- Each user can have multiple jobs
- Jobs can exist without a user (nullable `user_id`)
- Deleting a user sets `job.user_id` to NULL (SET NULL)

### Job → Tutorial (One-to-One)

- Each job has at most one tutorial
- Each tutorial belongs to exactly one job
- Deleting a job deletes its tutorial (CASCADE)

### Tutorial → Tutorial Steps (One-to-Many)

- Each tutorial has multiple ordered steps
- Steps are always associated with a tutorial
- Deleting a tutorial deletes all its steps (CASCADE)

### User → Refresh Tokens (One-to-Many)

- Each user can have multiple active refresh tokens
- Tokens are tied to a specific user
- Deleting a user deletes all their tokens (CASCADE)

---

## Performance Optimizations

### Indexing Strategy

1. **Single Column Indexes**:
   - `users.email`, `users.username` - Fast lookups during login
   - `jobs.status` - Filter by job status
   - `jobs.created_at`, `jobs.completed_at` - Time-based queries
   - `tutorials.title` - Search and filter tutorials

2. **Composite Indexes**:
   - `(user_id, status)` - User's jobs by status
   - `(user_id, created_at)` - User's jobs ordered by date
   - `(tutorial_id, step_number)` - Ordered step retrieval
   - `(user_id, expires_at)` - Token cleanup queries

3. **Index Benefits**:
   - Sorting by date: **3x faster** (15ms → 5ms)
   - Search queries: **<5ms** response time
   - Supports **230+ requests/second** under load

### Connection Pooling

Configured in `backend/core/database.py`:

```python
engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,          # Base connections
    max_overflow=20,       # Additional connections under load
    pool_recycle=1800,     # Recycle after 30 minutes
)
```

---

## Migrations

### Running Migrations

```bash
cd backend

# Apply all pending migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# View migration history
alembic history
```

### Creating a New Migration

```bash
# Auto-generate migration from model changes
alembic revision --autogenerate -m "description"

# Manual migration
alembic revision -m "description"
```

### Migration Files

Located in `backend/alembic/versions/`

Key migrations:

- `initial_schema.py` - Creates all base tables
- `add_user_tiers.py` - Adds tier system
- `add_tutorial_indexes.py` - Performance indexes
- `add_jwt_tables.py` - Authentication tables

---

## Data Integrity

### Constraints

1. **Unique Constraints**:
   - `users.email`, `users.username` - Prevent duplicates
   - `tutorials.job_id` - One tutorial per job
   - `refresh_tokens.token_jti` - Unique token IDs
   - `token_blacklist.token_jti` - Unique blacklist entries

2. **Foreign Key Constraints**:
   - Maintain referential integrity
   - Defined CASCADE and SET NULL behaviors
   - Prevent orphaned records

3. **Not Null Constraints**:
   - Essential fields cannot be empty
   - Enforced at database level

### Cascade Behaviors

| Parent | Child | Delete Behavior |
| --- | --- | --- |
| users | jobs | SET NULL |
| users | refresh_tokens | CASCADE |
| jobs | tutorials | CASCADE |
| tutorials | tutorial_steps | CASCADE |

---

## Backup and Maintenance

### Database Backup

```bash
# Full database backup
pg_dump -U postgres vid2doc > backup_$(date +%Y%m%d).sql

# Restore from backup
psql -U postgres vid2doc < backup_20260102.sql
```

### Maintenance Tasks

```sql
-- Vacuum and analyze (optimize performance)
VACUUM ANALYZE;

-- Check database size
SELECT pg_size_pretty(pg_database_size('vid2doc'));

-- View table sizes
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

### Cleanup Jobs

Automatic cleanup tasks (via background scheduler):

1. **Expired Refresh Tokens**: Delete tokens past expiration every 24 hours
2. **Expired Blacklisted Tokens**: Remove old blacklist entries weekly
3. **Old Job Data**: Archive/delete jobs older than 30 days (configurable)

---

## Environment-Specific Configuration

### Development

```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/vid2doc
DEBUG=True
```

### Testing

```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/vid2doc_test
DEBUG=False
```

### Production

```env
DATABASE_URL=postgresql://user:password@prod-server:5432/vid2doc
DEBUG=False
SSL_MODE=require
```

---

## Troubleshooting

### Common Issues

1. **Connection Refused**:
   - Verify PostgreSQL is running
   - Check `DATABASE_URL` in `.env`
   - Ensure database exists

2. **Migration Conflicts**:
   - Review migration history: `alembic history`
   - Resolve manually or recreate database

3. **Performance Issues**:
   - Run `ANALYZE` to update statistics
   - Check slow query log
   - Verify indexes are being used: `EXPLAIN ANALYZE <query>`

---

## Further Reading

- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Alembic Tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html)
- [PostgreSQL Performance Tuning](https://www.postgresql.org/docs/current/performance-tips.html)
- [Setup Guide](./setup-guide.md) - Installation and configuration
- [API Reference](./api-reference.md) - All API endpoints
