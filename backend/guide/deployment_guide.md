# Deployment Guide

This guide provides step-by-step instructions for deploying the Vid2Doc backend in a production environment.

## Prerequisites

- **Server**: Ubuntu 22.04 LTS (Recommended)
- **Python**: Version 3.10 or higher
- **Database**: PostgreSQL 14+
- **Process Manager**: Systemd (or Supervisor)
- **Web Server**: Nginx (as reverse proxy)

## 1. System Setup

Update system packages and install dependencies:

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3-pip python3-venv postgresql postgresql-contrib nginx git
```

## 2. PostgreSQL Setup

Create the database and user:

```sql
sudo -u postgres psql

CREATE DATABASE vid2doc_prod;
CREATE USER vid2doc_user WITH PASSWORD 'strong_password';
ALTER ROLE vid2doc_user SET client_encoding TO 'utf8';
ALTER ROLE vid2doc_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE vid2doc_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE vid2doc_prod TO vid2doc_user;
\q
```

## 3. Application Installation

Clone the repository and set up the virtual environment:

```bash
cd /opt
sudo git clone https://github.com/your-org/vid2doc.git
cd vid2doc/backend
sudo python3 -m venv venv
source venv/bin/activate
pip install -r backend_requirements.txt
```

## 4. Configuration

Copy the production environment template:

```bash
cp .env.production.example .env
nano .env
```

**Critical Settings to Change:**

- `SECRET_KEY`: Generate a secure random string.
- `DATABASE_URL`: `postgresql://vid2doc_user:strong_password@localhost/vid2doc_prod`
- `EMAIL_CONFIG`: Update SMTP settings.

## 5. Database Initialization

Run the initialization script to check connections and apply migrations:

```bash
python scripts/init_db.py
```

## 6. Systemd Service

Create a service file `/etc/systemd/system/vid2doc.service`:

```ini
[Unit]
Description=Gunicorn instance to serve Vid2Doc
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/opt/vid2doc/backend
Environment="PATH=/opt/vid2doc/backend/venv/bin"
ExecStart=/opt/vid2doc/backend/scripts/start_server.sh

[Install]
WantedBy=multi-user.target
```

Enable and start the service:

```bash
sudo systemctl start vid2doc
sudo systemctl enable vid2doc
```

## 7. Nginx Configuration

Create a config file at `/etc/nginx/sites-available/vid2doc`:

```nginx
server {
    listen 80;
    server_name api.vid2doc.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable the site:

```bash
sudo ln -s /etc/nginx/sites-available/vid2doc /etc/nginx/sites-enabled
sudo systemctl restart nginx
```

## 8. Health Check

Verify the deployment:

```bash
python scripts/health_check.py
```
