import api from '../utils/api';
import { API_ENDPOINTS, APP_CONFIG } from '../constants/api';
import type { LoginCredentials, RegisterCredentials, User } from '../types';

export interface TokenResponse {
    access_token: string;
    refresh_token: string;
    token_type: string;
    needs_username?: boolean;
    needs_onboarding?: boolean;
    user?: User;
}

// Toggle for testing without backend
const MOCK_MODE = import.meta.env.VITE_USE_MOCK === 'true';

const getMockUser = (): User | null => {
    try {
        const stored = localStorage.getItem('mock_user');
        return stored ? JSON.parse(stored) : null;
    } catch (e) {
        console.error('Failed to parse mock user:', e);
        return null;
    }
};

const setMockUser = (user: User | null) => {
    try {
        if (user) {
            localStorage.setItem('mock_user', JSON.stringify(user));
        } else {
            localStorage.removeItem('mock_user');
        }
    } catch (e) {
        console.error('Failed to set mock user:', e);
    }
};

const sleep = (ms: number) => new Promise(resolve => setTimeout(resolve, ms));

/**
 * Authentication service for user registration, login, logout, and token management
 */
export const authService = {
    /**
     * Register a new user
     * @param credentials Registration details (email, username, password)
     * @returns Created user profile
     */
    register: async (credentials: RegisterCredentials): Promise<User> => {
        if (MOCK_MODE) {
            await sleep(500);
            const mockUser: User = {
                id: 'mock-user-id',
                username: credentials.username || `user_${Math.random().toString(36).substring(7)}`,
                email: credentials.email,
                is_active: true,
                is_superuser: false,
                created_at: new Date().toISOString(),
                tier: credentials.tier || 'free'
            };
            setMockUser(mockUser);
            return mockUser;
        }
        const response = await api.post<User>(API_ENDPOINTS.AUTH.REGISTER, credentials);
        return response.data;
    },

    /**
     * Login with username and password
     * Note: Backend uses OAuth2PasswordRequestForm which expects form data
     * @param credentials Login credentials (username, password)
     * @returns Access and refresh tokens
     */
    login: async (credentials: LoginCredentials): Promise<TokenResponse> => {
        if (MOCK_MODE) {
            await sleep(500);
            let mockUser = getMockUser();
            if (!mockUser) {
                mockUser = {
                    id: 'mock-user-id',
                    username: credentials.username,
                    email: `${credentials.username}@example.com`,
                    is_active: true,
                    is_superuser: false,
                    created_at: new Date().toISOString(),
                    tier: 'pro'
                };
                setMockUser(mockUser);
            }
            localStorage.setItem(APP_CONFIG.TOKEN_KEY, 'mock-access-token');
            localStorage.setItem(APP_CONFIG.REFRESH_TOKEN_KEY, 'mock-refresh-token');
            return {
                access_token: 'mock-access-token',
                refresh_token: 'mock-refresh-token',
                token_type: 'bearer'
            };
        }
        try {
            console.log('[AUTH SERVICE] Login attempt for:', credentials.username);
            // Backend expects OAuth2 form data format, not JSON
            const formData = new URLSearchParams();
            formData.append('username', credentials.username);
            formData.append('password', credentials.password);
            if (credentials.remember_me) {
                formData.append('remember_me', 'true');
            }

            const response = await api.post<TokenResponse>(
                API_ENDPOINTS.AUTH.LOGIN,
                formData,
                {
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                    },
                }
            );

            console.log('[AUTH SERVICE] Login successful');
            // Store tokens
            const { access_token, refresh_token } = response.data;
            localStorage.setItem(APP_CONFIG.TOKEN_KEY, access_token);
            localStorage.setItem(APP_CONFIG.REFRESH_TOKEN_KEY, refresh_token);

            return response.data;
        } catch (error) {
            console.error('[AUTH SERVICE] Login failed:', error);
            throw error;
        }
    },

    /**
     * Logout and revoke refresh token
     */
    logout: async (): Promise<void> => {
        const refreshToken = localStorage.getItem(APP_CONFIG.REFRESH_TOKEN_KEY);

        if (refreshToken) {
            try {
                await api.post(API_ENDPOINTS.AUTH.LOGOUT, {
                    refresh_token: refreshToken,
                });
            } catch (error) {
                // Continue logout even if backend call fails
                console.error('Logout error:', error);
            }
        }

        if (MOCK_MODE) {
            setMockUser(null);
        }
        if (MOCK_MODE) {
            setMockUser(null);
        }
        // Clear tokens from localStorage
        localStorage.removeItem(APP_CONFIG.TOKEN_KEY);
        localStorage.removeItem(APP_CONFIG.REFRESH_TOKEN_KEY);
    },

    /**
     * Refresh access token using refresh token
     * @throws Error if no refresh token is available
     * @returns New access and refresh tokens
     */
    refreshToken: async (): Promise<TokenResponse> => {
        const refreshToken = localStorage.getItem(APP_CONFIG.REFRESH_TOKEN_KEY);

        if (!refreshToken) {
            throw new Error('No refresh token available');
        }

        const response = await api.post<TokenResponse>(
            API_ENDPOINTS.AUTH.REFRESH,
            { refresh_token: refreshToken }
        );

        // Update tokens in localStorage
        const { access_token, refresh_token: new_refresh_token } = response.data;
        localStorage.setItem(APP_CONFIG.TOKEN_KEY, access_token);
        localStorage.setItem(APP_CONFIG.REFRESH_TOKEN_KEY, new_refresh_token);

        return response.data;
    },

    /**
     * Get current authenticated user
     */
    getCurrentUser: async (): Promise<User> => {
        if (MOCK_MODE) {
            await sleep(300);
            return getMockUser() || {
                id: 'mock-user-id',
                username: 'mockuser',
                email: 'mock@example.com',
                is_active: true,
                is_superuser: false,
                created_at: new Date().toISOString(),
                tier: 'pro'
            };
        }
        if (MOCK_MODE) {
            await sleep(300);
            return getMockUser() || {
                id: 'mock-user-id',
                username: 'mockuser',
                email: 'mock@example.com',
                is_active: true,
                is_superuser: false,
                created_at: new Date().toISOString(),
                tier: 'pro'
            };
        }
        const response = await api.get<User>(API_ENDPOINTS.AUTH.ME);
        return response.data;
    },

    /**
     * Check if user is authenticated (has valid tokens)
     */
    isAuthenticated: (): boolean => {
        return !!localStorage.getItem(APP_CONFIG.TOKEN_KEY);
    },

    /**
     * Clear all authentication data
     */
    clearAuth: (): void => {
        localStorage.removeItem(APP_CONFIG.TOKEN_KEY);
        localStorage.removeItem(APP_CONFIG.REFRESH_TOKEN_KEY);
    },

    /**
     * Verify email address
     * @param token Verification token
     */
    verifyEmail: async (token: string): Promise<{ message: string }> => {
        if (MOCK_MODE) {
            await sleep(500);
            return { message: "Email verified successfully" };
        }
        const response = await api.post(API_ENDPOINTS.AUTH.VERIFY_EMAIL, { token });
        return response.data;
    },

    /**
     * Resend verification email
     * @param email User email
     */
    resendVerification: async (email: string): Promise<{ message: string }> => {
        if (MOCK_MODE) {
            await sleep(500);
            return { message: "Verification email sent" };
        }
        const response = await api.post(API_ENDPOINTS.AUTH.RESEND_VERIFICATION, { email });
        return response.data;
    },

    /**
     * Request password reset
     * @param email User email
     */
    forgotPassword: async (email: string): Promise<{ message: string }> => {
        if (MOCK_MODE) {
            await sleep(500);
            return { message: "Reset instructions sent" };
        }
        const response = await api.post(API_ENDPOINTS.AUTH.FORGOT_PASSWORD, { email });
        return response.data;
    },

    /**
     * Reset password
     * @param token Reset token
     * @param newPassword New password
     */
    resetPassword: async (token: string, newPassword: string): Promise<{ message: string }> => {
        if (MOCK_MODE) {
            await sleep(500);
            return { message: "Password reset successfully" };
        }
        const response = await api.post(API_ENDPOINTS.AUTH.RESET_PASSWORD, {
            token,
            new_password: newPassword
        });
        return response.data;
    },
    /**
     * Update user profile
     * @param data Profile update data (username, role, referral_source)
     */
    updateProfile: async (data: Partial<User>): Promise<User> => {
        if (MOCK_MODE) {
            await sleep(500);
            return getMockUser() || { id: 'mock', email: 'test', username: 'test', is_active: true, is_superuser: false, created_at: '', ...data };
        }
        const response = await api.put<User>(API_ENDPOINTS.USER.PROFILE, data);
        return response.data;
    },
};
