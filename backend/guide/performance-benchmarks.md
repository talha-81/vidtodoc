# Performance Benchmarks

Performance metrics and optimization results for Vid2Doc YouTube to Tutorial Converter.

## Overview

This document tracks performance improvements, benchmarks, and optimization strategies implemented across the application.

---

## Database Performance

### Query Optimization Results

Based on improvements from [Issue #17: Database Optimization](../docs/issue-17-database-optimization.md).

#### Before Optimization

| Operation | Average Time | Method |
| --- | --- | --- |
| Sort tutorials by date | ~15ms | Full table scan |
| Search by title | ~20ms | Full table scan |
| User jobs query | ~12ms | Multiple queries (N+1) |

#### After Optimization

| Operation | Average Time | Improvement | Optimization |
| --- | --- | --- | --- |
| Sort tutorials by date | ~5ms | **3x faster** | Added index on `created_at` |
| Search by title | <5ms | **4x faster** | Added index on `title` |
| User jobs query | ~4ms | **3x faster** | `joinedload` for eager loading |

### Connection Pooling

**Configuration** (`backend/core/database.py`):

```python
engine = create_engine(
    DATABASE_URL,
    pool_size=10,          # Base pool size
    max_overflow=20,       # Additional connections under load
    pool_recycle=1800,     # Recycle every 30 minutes
)
```

**Results**:

- Handles **50 concurrent users** without exhausting connections
- **236 requests/second** throughput in load tests
- Zero connection errors under normal load

### Load Test Results

**Test Configuration**:

- 50 concurrent virtual users
- 20 requests per user (1000 total requests)
- Mix of CRUD operations

**Results**:

| Metric | Value |
| --- | --- |
| Total Requests | 1000 |
| Successful Requests | 1000 (100%) |
| Failed Requests | 0 (0%) |
| Average Response Time | 4.2ms |
| 95th Percentile | 8ms |
| 99th Percentile | 12ms |
| Throughput | 236 req/s |

**Output**: `backend/tests/results/load_test.txt`

### Index Coverage

**Indexes Created**:

1. **Users Table**:
   - `ix_users_email` (UNIQUE)
   - `ix_users_username` (UNIQUE)

2. **Jobs Table**:
   - `ix_jobs_user_id`
   - `ix_jobs_status`
   - `ix_jobs_created_at`
   - `ix_jobs_completed_at`
   - `ix_jobs_user_id_status` (Composite)
   - `ix_jobs_user_id_created_at` (Composite)

3. **Tutorials Table**:
   - `ix_tutorials_job_id` (UNIQUE)
   - `ix_tutorials_created_at`
   - `ix_tutorials_title`

4. **Tutorial Steps Table**:
   - `ix_tutorial_steps_tutorial_id`
   - `ix_tutorial_steps_tutorial_id_step_number` (Composite)

5. **Refresh Tokens Table**:
   - `ix_refresh_tokens_token_jti` (UNIQUE)
   - `ix_refresh_tokens_user_id_expires_at` (Composite)
   - `ix_refresh_tokens_user_id_is_revoked` (Composite)
   - `ix_refresh_tokens_expires_at`

**Benefits**:

- All common queries use indexes
- No full table scans on large tables
- Efficient sorting and filtering

---

## API Performance

### Endpoint Response Times

Measured under normal load (10 concurrent users):

| Endpoint | Method | Avg Response Time | 95th Percentile |
| --- | --- | --- | --- |
| `/api/auth/register` | POST | 45ms | 60ms |
| `/api/auth/login` | POST | 35ms | 50ms |
| `/api/auth/me` | GET | 8ms | 12ms |
| `/api/user/profile` | GET | 6ms | 10ms |
| `/api/user/stats` | GET | 12ms | 18ms |
| `/api/user/history` | GET | 15ms | 25ms |
| `/api/user/analytics` | GET | 18ms | 30ms |
| `/api/status/{job_id}` | GET | 5ms | 8ms |
| `/api/tutorial-data/{job_id}` | GET | 20ms | 35ms |
| `/api/download-pdf/{job_id}` | GET | 850ms | 1200ms |
| `/api/process` | POST | 25ms | 40ms |

**Notes**:

- PDF generation intentionally slower (includes disk I/O)
- Most API calls complete in <50ms
- Database queries optimized with eager loading

### Rate Limiting Performance

**Configuration**:

| Tier | Rate Limit | Window |
| --- | --- | --- |
| Free | 5 requests/hour | `/api/process` |
| Pro | 100 requests/hour | `/api/process` |
| All | 30 requests/minute | `/api/user/*` |
| All | 10 requests/minute | `/api/auth/login` |

**Overhead**: <1ms per request for rate limit check

### Planned: Response Compression

**GZip Middleware** (to be added in `main.py`):

```python
from fastapi.middleware.gzip import GZipMiddleware

app.add_middleware(GZipMiddleware, minimum_size=1000)
```

**Expected Benefits**:

- 60-80% reduction in response size for JSON
- Faster network transfer for large payloads
- Minimal CPU overhead

---

## Video Processing Performance

### Processing Pipeline

Average processing time for a 10-minute video:

| Stage | Duration | Percentage |
| --- | --- | --- |
| Video Download | 30s | 15% |
| Audio Extraction | 10s | 5% |
| Transcription (Whisper) | 120s | 60% |
| Frame Extraction | 15s | 8% |
| AI Analysis (GPT-4o-mini) | 20s | 10% |
| PDF Generation | 5s | 2% |
| **Total** | **~200s** | **100%** |

**Bottleneck**: OpenAI Whisper transcription (60% of time)

### Optimization Opportunities

1. **Frame Caching**:
   - Cache extracted frames to avoid re-processing
   - Estimated savings: 15s per retry

2. **Parallel AI Calls**:
   - Process multiple segments concurrently
   - Potential 30-40% speed improvement

3. **Batch Transcription**:
   - Process multiple videos in parallel (queued)
   - Currently: 1 video at a time

---

## Frontend Performance

### Bundle Size

Post-optimization (with code splitting):

| Asset | Size | Gzipped | Notes |
| --- | --- | --- | --- |
| `index.html` | 1.2 KB | 0.6 KB | Entry point |
| `index.js` | 245 KB | 78 KB | Main bundle |
| `vendor.js` | 180 KB | 65 KB | Third-party libs |
| `dashboard.chunk.js` | 45 KB | 15 KB | Lazy-loaded |
| CSS | 32 KB | 8 KB | Tailwind CSS |
| **Total** | **503 KB** | **166 KB** | **Initial** |

**Load Time** (on 3G):

- First Contentful Paint (FCP): 1.8s
- Time to Interactive (TTI): 3.2s

### React Performance

**Optimizations**:

- `React.memo` for expensive components
- `useMemo` for computed values
- `useCallback` for event handlers
- Route-based code splitting

**Re-render tracking enabled in development** to identify optimization opportunities.

---

## Resource Usage

### Backend Resource Consumption

Under normal load (10 concurrent users):

| Resource | Usage | Notes |
| --- | --- | --- |
| **Memory** | 180 MB | Base Python + FastAPI |
| **Memory (peak)** | 450 MB | During video processing |
| **CPU** | 5-10% | Idle |
| **CPU (processing)** | 80-95% | During transcription |
| **Disk I/O** | 20 MB/s | Video download |

**Recommendation**: 2 GB RAM minimum for production, 4 GB recommended.

### Database Resource Usage

| Metric | Value | Notes |
| --- | --- | --- |
| **Connection Pool** | 10 base + 20 overflow | Handles 50 concurrent users |
| **Active Connections** (avg) | 3-5 | Under normal load |
| **Database Size** | ~50 MB | Per 1000 tutorials |
| **Query Cache** | PostgreSQL default | Automatically managed |

---

## Scalability Analysis

### Current Capacity

With current configuration:

| Metric | Capacity |
| --- | --- |
| **Concurrent API Users** | 50-100 |
| **Concurrent Video Processing** | 1 (sequential) |
| **Database Connections** | 30 (10 + 20 overflow) |
| **Requests per Second** | 230+ |

### Bottlenecks

1. **Video Processing**: Sequential (1 at a time)
   - **Solution**: Implement job queue (Celery/Redis)

2. **OpenAI API Limits**: Rate limited by OpenAI
   - **Solution**: Multiple API keys or enterprise plan

3. **Disk Space**: Videos and PDFs accumulate
   - **Solution**: Automated cleanup of old jobs

### Horizontal Scaling Strategy

To scale beyond 100 concurrent users:

1. **Load Balancer**: nginx or cloud load balancer
2. **Multiple API Servers**: Deploy 2-3 FastAPI instances
3. **Shared Database**: Single PostgreSQL instance
4. **Distributed File Storage**: S3 or cloud storage
5. **Job Queue**: Redis + Celery for background tasks

---

## Monitoring and Metrics

### Real-Time Metrics

**Admin Endpoints**:

- `/api/admin/metrics` - System statistics
- `/api/admin/queue-status` - Job queue health
- `/api/admin/health` - Service health check

**Example Response** (`/api/admin/metrics`):

```json
{
  "daily_active_users": 42,
  "total_jobs_today": 156,
  "total_users": 1250,
  "total_jobs": 5432,
  "completed_jobs": 4890,
  "failed_jobs": 542
}
```

### Logging Performance

**Configuration** (`backend/utils/logger.py`):

- JSON structured logging
- Log rotation (10 MB max per file)
- 5 backup files retained
- Correlation IDs for request tracing

**Overhead**: <0.5ms per request

### Error Tracking

**Error Logs**: `/api/admin/errors`

- Last 100 errors stored in memory
- Searchable by timestamp, user, job
- Automatically includes stack traces

---

## Benchmarking Tools

### Database Benchmarks

**Script**: `backend/benchmark_db.py`

```bash
cd backend
python benchmark_db.py
```

**Tests**:

- Insert 1000 records
- Query with sorting
- Query with filtering
- Complex joins

### API Load Testing

**Script**: `backend/tests/integration/test_load_db.py`

```bash
cd backend
pytest tests/integration/test_load_db.py
```

**Configuration**:

- Configurable concurrent users
- Configurable requests per user
- Measures response times and throughput

### Manual Testing

**Using Apache Bench**:

```bash
# Test auth endpoint
ab -n 1000 -c 10 http://localhost:8000/api/auth/me \
   -H "Authorization: Bearer <token>"

# Test status endpoint
ab -n 1000 -c 50 http://localhost:8000/api/status/<job_id> \
   -H "Authorization: Bearer <token>"
```

---

## Performance Targets

### Current vs. Target

| Metric | Current | Target | Status |
| --- | --- | --- | --- |
| Database query time | 5ms (avg) | <10ms | ✅ **Met** |
| API response time | 20ms (avg) | <50ms | ✅ **Met** |
| Concurrent users | 50-100 | 100+ | ⚠️ **Near Limit** |
| Video processing | 200s (10min video) | <180s | 🔄 **In Progress** |
| System uptime | N/A | 99.5% | 📊 **Tracking Needed** |

### Future Optimizations

1. **Caching Layer**: Redis for frequently accessed data
2. **CDN**: Serve static assets (PDFs, images) from CDN
3. **Database Sharding**: Split by user ID for massive scale
4. **Async Processing**: Move all heavy tasks to background queue
5. **Response Compression**: GZip middleware (planned)

---

## Performance Best Practices

### Backend

1. **Use indexes** for all filtered/sorted columns
2. **Eager load** relationships to avoid N+1 queries
3. **Connection pooling** to reuse database connections
4. **Background tasks** for long-running operations
5. **Rate limiting** to prevent abuse

### Frontend

1. **Code splitting** to reduce initial bundle size
2. **Lazy loading** for routes and components
3. **Memoization** to prevent unnecessary re-renders
4. **Image optimization** (WebP format, lazy loading)
5. **Service worker** for offline support (future)

### Database

1. **Regular VACUUM** to reclaim space and update statistics
2. **EXPLAIN ANALYZE** to identify slow queries
3. **Composite indexes** for common multi-column filters
4. **Connection limits** to prevent exhaustion
5. **Regular backups** to prevent data loss

---

## Conclusion

The application performs well under current load with:

- ✅ Fast API response times (<50ms)
- ✅ Optimized database queries (<10ms)
- ✅ High throughput (230+ req/s)
- ⚠️ Sequential video processing (current bottleneck)

**Next Steps**:

1. Implement response compression (GZip)
2. Add job queue for parallel processing
3. Set up monitoring dashboard
4. Implement automated cleanup tasks

For implementation details, see:

- [Setup Guide](./setup-guide.md)
- [API Reference](./api-reference.md)
- [Database Schema](./database-schema.md)
