# Troubleshooting Guide

## 1. Database Connection Failures

**Symptoms:**

- Application fails to start.
- `health_check.py` returns failure.
- Logs show `OperationalError` or `Connection refused`.

**Solutions:**

- Verify PostgreSQL service is running: `sudo systemctl status postgresql`
- Check `DATABASE_URL` in `.env` is correct.
- Ensure firewall (UFW) allows traffic on port 5432 (if DB is remote).

## 2. Migration Issues

**Symptoms:**

- Errors during `scripts/init_db.py`.
- "Table not found" errors in application logs.

**Solutions:**

- Run `alembic current` to see current revision.
- Run `alembic history` to see available revisions.
- Attempt to upgrade manually: `alembic upgrade head`.

## 3. Permission Errors

**Symptoms:**

- `Permission denied` when running scripts.
- Logs cannot be written.

**Solutions:**

- Ensure the user running the app (e.g., `www-data` or `ubuntu`) has ownership of `backend/logs` and `backend/media`.
- `sudo chown -R user:group /opt/vid2doc/backend/logs`

## 4. SMTP / Email Issues

**Symptoms:**

- Verification emails not arriving.
- "Authentication failed" logs.

**Solutions:**

- Verify `MAIL_USERNAME` and `MAIL_PASSWORD` in `.env`.
- Check if `MAIL_PORT` matches your provider (587 vs 465).
- Ensure `VALIDATE_CERTS=True` is appropriate for your environment.

## 5. Viewing Logs

- **Application Logs**: Check `backend/logs/vid2doc.log` (if configured) or stdout.
- **Systemd Logs**: `sudo journalctl -u vid2doc -f`
- **Nginx Logs**: `/var/log/nginx/error.log`
