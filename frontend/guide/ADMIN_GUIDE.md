# Vid2Doc Admin Guide

This guide is intended for system administrators responsible for managing the Vid2Doc platform.

## Table of Contents

1. [Accessing the Admin Panel](#accessing-the-admin-panel)
2. [System Dashboard](#system-dashboard)
3. [User Management](#user-management)
4. [System Logs](#system-logs)

---

## Accessing the Admin Panel

1. Log in with an account that has `superuser` privileges.
2. Navigate to `/admin` in the browser address bar.
3. *Note: Regular users attempting to access this route will be redirected.*

---

## System Dashboard

The Admin Dashboard provides a high-level health check of the system.

### Key Metrics

- **Total Users**: Registered accounts.
- **Active Users**: Users who logged in within the last 30 days.
- **Total Jobs**: Cumulative processing jobs since inception.
- **Error Rate**: Percentage of jobs resulting in failure.

### Queue Status

Monitor the background worker queues:

- **Pending**: Jobs waiting to be picked up.
- **Processing**: Jobs currently executing.
- **Failed**: Jobs that errored out.

---

## User Management

Navigate to the **Users** tab.

### Features

- **List View**: See all registered users with their ID, Email, and Status.
- **Verification**: Manually verify users (if email auth is failing).
- **Deactivate**: Suspend user accounts for policy violations.
- **Promote**: Grant admin privileges to other users.

---

## System Logs

Navigate to the **Logs** tab.

- View real-time application logs.
- Filter by:
  - **Level**: Info, Warning, Error.
  - **Service**: API, Worker, Database.
- Use this section to investigate specific job failures or system-wide issues.

---

*For technical support, contact the DevOps team.*
