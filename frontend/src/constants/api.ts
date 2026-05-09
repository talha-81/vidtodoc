// API Base URL
export const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

// API Endpoints
export const API_ENDPOINTS = {
    AUTH: {
        LOGIN: '/auth/login',
        REGISTER: '/auth/register',
        LOGOUT: '/auth/logout',
        REFRESH: '/auth/refresh',
        ME: '/auth/me',
        VERIFY_EMAIL: '/auth/verify-email',
        RESEND_VERIFICATION: '/auth/resend-verification',
        FORGOT_PASSWORD: '/auth/forgot-password',
        RESET_PASSWORD: '/auth/reset-password',
    },
    USER: {
        STATS: '/user/stats',
        HISTORY: '/user/history',
        PROFILE: '/user/profile',
        UPGRADE: '/user/upgrade',
    },
    ADMIN: {
        USERS: '/admin/users',
        METRICS: '/admin/metrics',
        QUEUE_STATUS: '/admin/queue-status',
        HEALTH: '/admin/health',
        CLEANUP_TOKENS: '/admin/cleanup-tokens',
        ERRORS: '/admin/errors',
    },
    VIDEO: {
        PROCESS: '/process',
        STATUS: '/status',
        TUTORIAL: '/tutorial',
        TUTORIAL_DATA: '/tutorial-data',
        DOWNLOAD_PDF: '/download-pdf',
    },
    JOBS: {
        DELETE: '/jobs',
    },
    DEFAULT: {
        HEALTH: '/health',
    },
} as const;

// App Configuration
export const APP_CONFIG = {
    APP_NAME: 'Vid2Doc',
    TOKEN_KEY: 'auth_token',
    REFRESH_TOKEN_KEY: 'refresh_token',
} as const;
