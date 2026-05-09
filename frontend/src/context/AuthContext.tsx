import { useReducer, useEffect, useCallback, useMemo } from 'react';
import type { ReactNode } from 'react';
import { authReducer, initialState } from './authReducer';
import type { LoginCredentials, RegisterCredentials, ApiError } from '../types';
import { authService } from '../services/auth';
import { AuthContext } from './auth-context';

export const AuthProvider = ({ children }: { children: ReactNode }) => {
    const [state, dispatch] = useReducer(authReducer, initialState);

    useEffect(() => {
        // Check for stored token on mount and fetch user profile
        const initAuth = async () => {
            try {
                if (authService.isAuthenticated()) {
                    try {
                        const user = await authService.getCurrentUser();
                        const token = localStorage.getItem('auth_token') || '';
                        dispatch({ type: 'LOGIN_SUCCESS', payload: { user, token } });
                    } catch {
                        // Token is invalid or expired, clear it
                        authService.clearAuth();
                        // Ensure we stop loading even if session fetch fails
                        dispatch({ type: 'AUTH_CHECK_COMPLETE' });
                    }
                } else {
                    // No token, just stop loading
                    dispatch({ type: 'AUTH_CHECK_COMPLETE' });
                }
            } catch {
                dispatch({ type: 'AUTH_CHECK_COMPLETE' });
            }
        };

        initAuth();
    }, []);

    const login = useCallback(async (credentials: LoginCredentials) => {
        dispatch({ type: 'LOGIN_START' });
        try {
            const tokenResponse = await authService.login(credentials);

            // Fetch user profile if not included in login response
            let user = tokenResponse.user;
            if (!user) {
                user = await authService.getCurrentUser();
            }

            dispatch({
                type: 'LOGIN_SUCCESS',
                payload: {
                    user,
                    token: tokenResponse.access_token
                }
            });

            return tokenResponse;
        } catch (err: unknown) {
            const error = err as ApiError;
            console.error('AuthContext login error:', error);

            // Handle specific status codes
            const status = error.status;
            let errorMessage = error.message || 'Login failed';

            if (status === 401) {
                errorMessage = 'Incorrect credentials';
            } else if (status === 404 || status === 402) {
                errorMessage = 'User not registered';
            } else if (status === 403) {
                // Auto resend verification
                try {
                    await authService.resendVerification(credentials.username);
                } catch (resendError) {
                    console.error('Failed to auto-resend verification:', resendError);
                }
                errorMessage = 'Account unverified';
            }

            dispatch({
                type: 'LOGIN_FAILURE',
                payload: errorMessage
            });

            // Re-throw with the cleaner message for components to handle
            throw new Error(errorMessage);
        }
    }, []);

    const resendVerification = useCallback(async (email: string) => {
        try {
            return await authService.resendVerification(email);
        } catch (error) {
            console.error('Resend verification failed:', error);
            throw error;
        }
    }, []);

    const register = useCallback(async (credentials: RegisterCredentials) => {
        dispatch({ type: 'REGISTER_START' });
        try {
            await authService.register(credentials);

            // Note: We no longer auto-login to enforce email verification
            dispatch({ type: 'REGISTER_COMPLETE' });
        } catch (error: unknown) {
            const errorMessage = (error as { message?: string })?.message || 'Registration failed';
            dispatch({
                type: 'REGISTER_FAILURE',
                payload: errorMessage
            });
            throw error;
        }
    }, []);

    const logout = useCallback(async () => {
        try {
            await authService.logout();
        } catch (error) {
            // Continue with logout even if API call fails
            console.error('Logout error:', error);
        } finally {
            dispatch({ type: 'LOGOUT' });
        }
    }, []);

    const clearError = useCallback(() => {
        // Prevent unnecessary dispatches - checks state ref, so we depend on state.error?
        // Actually, dispatch is stable. But we need to check current state.
        // We can pass a function to dispatch or check refs?
        // Simpler: Just allow dispatch. The reducer handles no-op if logic allows,
        // but here we want to avoid dispatching if not needed to avoid re-render.
        // Since we can't access 'state' in strict callback without dependency,
        // let's just dispatch. The loop was caused by clearError changing ref, not the dispatch itself.
        dispatch({ type: 'CLEAR_ERROR' });
    }, []);

    const refetchUser = useCallback(async () => {
        try {
            const user = await authService.getCurrentUser();
            const token = localStorage.getItem('auth_token') || '';
            dispatch({ type: 'LOGIN_SUCCESS', payload: { user, token } });
        } catch (error) {
            console.error('Failed to refetch user:', error);
            throw error;
        }
    }, []);

    const contextValue = useMemo(() => ({
        ...state,
        login,
        register,
        logout,
        clearError,
        refetchUser,
        resendVerification
    }), [state, login, register, logout, clearError, refetchUser, resendVerification]);

    return (
        <AuthContext.Provider value={contextValue}>
            {children}
        </AuthContext.Provider>
    );
};

