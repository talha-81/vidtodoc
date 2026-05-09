import axios, { AxiosError } from 'axios';
import type { InternalAxiosRequestConfig, AxiosResponse } from 'axios';
import { API_BASE_URL, APP_CONFIG, API_ENDPOINTS } from '../constants/api';
import type { ApiError } from '../types';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
    timeout: 30000, // 30 seconds default timeout
});

// Flag to prevent multiple simultaneous token refresh requests
let isRefreshing = false;
let failedQueue: Array<{
    resolve: (value?: unknown) => void;
    reject: (reason?: unknown) => void;
}> = [];

const processQueue = (error: Error | null, token: string | null = null) => {
    // Process the queue of failed requests
    failedQueue.forEach(prom => {
        if (error) {
            // If refresh failed, reject all queued requests
            prom.reject(error);
        } else {
            // If refresh succeeded, resolve the promise so the request can be retried
            // The actual retry happens in the 'then' block where this promise was created
            prom.resolve(token);
        }
    });

    failedQueue = [];
};

// Request interceptor - Add auth token to requests
api.interceptors.request.use(
    (config: InternalAxiosRequestConfig) => {
        const token = localStorage.getItem(APP_CONFIG.TOKEN_KEY);
        if (token && config.headers) {
            config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
    },
    (error: AxiosError) => {
        return Promise.reject(error);
    }
);

// Response interceptor - Handle errors globally and token refresh
api.interceptors.response.use(
    (response: AxiosResponse) => {
        return response;
    },
    async (error: AxiosError) => {
        const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean };

        // Handle 401 Unauthorized - Try to refresh token
        if (error.response?.status === 401 && !originalRequest._retry) {
            // Don't try to refresh if we're already on the login/register/refresh endpoints
            const isAuthEndpoint = originalRequest.url?.includes('/auth/login') ||
                originalRequest.url?.includes('/auth/register') ||
                originalRequest.url?.includes('/auth/refresh');

            // Don't try to refresh if we are in the middle of login/onboarding/verification
            // This prevents stale session tokens from previous accounts causing loops/errors
            const isAuthFlowPage = window.location.pathname.includes('/login') ||
                window.location.pathname.includes('/verify-email') ||
                window.location.pathname.includes('/set-username') ||
                window.location.pathname.includes('/onboarding');

            if (isAuthEndpoint || isAuthFlowPage) {
                console.log('API Error Interceptor: Auth endpoint or flow page detected, rejecting error');
                const apiError = createApiError(error);
                console.log('Created ApiError:', apiError);
                return Promise.reject(apiError);
            }

            if (isRefreshing) {
                // If a refresh is already in progress, we don't want to start another one.
                // Instead, we queue this request. It will be resolved or rejected when checks
                // the current refresh request completes.
                return new Promise((resolve, reject) => {
                    failedQueue.push({ resolve, reject });
                })
                    .then(() => {
                        // When the queue is processed (refresh succeeded), we retry the original request
                        // The new token will be automatically added by the request interceptor
                        return api(originalRequest);
                    })
                    .catch(err => {
                        // If refresh failed, this queued request also fails
                        return Promise.reject(err);
                    });
            }

            originalRequest._retry = true;
            isRefreshing = true;

            const refreshToken = localStorage.getItem(APP_CONFIG.REFRESH_TOKEN_KEY);

            if (!refreshToken) {
                // No refresh token, logout user
                handleLogout();
                return Promise.reject(createApiError(error));
            }

            try {
                // Call refresh endpoint
                const response = await axios.post(
                    `${API_BASE_URL}${API_ENDPOINTS.AUTH.REFRESH}`,
                    { refresh_token: refreshToken }
                );

                const { access_token, refresh_token: new_refresh_token } = response.data;

                // Update tokens
                localStorage.setItem(APP_CONFIG.TOKEN_KEY, access_token);
                localStorage.setItem(APP_CONFIG.REFRESH_TOKEN_KEY, new_refresh_token);

                // Update authorization header
                if (originalRequest.headers) {
                    originalRequest.headers.Authorization = `Bearer ${access_token}`;
                }

                // Process queued requests
                processQueue(null, access_token);

                // Retry original request
                return api(originalRequest);
            } catch (refreshError) {
                // Refresh failed, logout user
                processQueue(refreshError as Error, null);
                handleLogout();
                return Promise.reject(createApiError(error));
            } finally {
                isRefreshing = false;
            }
        }

        return Promise.reject(createApiError(error));
    }
);

/**
 * Create a standardized API error from Axios error
 */
function createApiError(error: AxiosError): ApiError {
    console.log('[API] Creating API error from:', error);
    console.log('[API] Response status:', error.response?.status);
    console.log('[API] Response data:', error.response?.data);

    const apiError: ApiError = {
        message: 'An error occurred',
        status: error.response?.status,
    };

    if (error.response) {
        // Server responded with error
        const data = error.response.data;

        let detail: string | undefined;
        let message: string | undefined;
        let code: string | undefined;
        let error_type: string | undefined;

        if (typeof data === 'string') {
            message = data;
        } else if (typeof data === 'object' && data !== null) {
            const d = data as Record<string, unknown>;
            detail = typeof d.detail === 'string' ? d.detail : undefined;
            message = typeof d.message === 'string' ? d.message : undefined;
            code = typeof d.code === 'string' ? d.code : undefined;
            error_type = typeof d.error_type === 'string' ? d.error_type : undefined;
        }

        // FastAPI returns errors in 'detail' field
        apiError.message = detail || message || error.message;
        apiError.code = code || error_type;

        console.log('[API] Extracted detail:', detail);
        console.log('[API] Extracted message:', message);
        console.log('[API] Final apiError.message:', apiError.message);

        // Map common HTTP status codes to user-friendly messages
        switch (error.response.status) {
            case 400:
                apiError.message = detail || 'Bad request';
                break;
            case 401:
                // Always use the server message for 401 errors
                apiError.message = detail || message || 'Unauthorized. Please login again.';
                break;
            case 403:
                // Keep the detailed message for email verification
                apiError.message = detail || 'Access forbidden';
                break;
            case 404:
                apiError.message = detail || 'Resource not found';
                break;
            case 429:
                apiError.message = 'Too many requests. Please try again later.';
                break;
            case 500:
                apiError.message = detail || 'Internal server error';
                break;
            case 503:
                apiError.message = detail || 'Service temporarily unavailable';
                break;
        }
    } else if (error.request) {
        // Request made but no response
        if (error.code === 'ECONNABORTED') {
            apiError.message = 'Request timeout. Please try again.';
        } else {
            apiError.message = 'No response from server. Please check your connection.';
        }
    } else {
        // Error setting up request
        apiError.message = error.message;
    }

    console.log('[API] Returning apiError:', apiError);
    return apiError;
}

/**
 * Handle logout - clear tokens and redirect to login
 */
function handleLogout() {
    localStorage.removeItem(APP_CONFIG.TOKEN_KEY);
    localStorage.removeItem(APP_CONFIG.REFRESH_TOKEN_KEY);

    // Only redirect if not already on login page
    if (!window.location.pathname.includes('/login')) {
        window.location.href = '/login';
    }
}

export default api;
