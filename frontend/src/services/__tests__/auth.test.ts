
import { describe, it, expect, vi, beforeEach } from 'vitest';
import type { Mock } from 'vitest';
import { authService } from '../auth';
import api from '../../utils/api';
import { API_ENDPOINTS, APP_CONFIG } from '../../constants/api';

// Mock the API module
vi.mock('../../utils/api', () => ({
    default: {
        post: vi.fn(),
        get: vi.fn(),
    },
}));

describe('AuthService', () => {
    // Mock localStorage
    const localStorageMock = (() => {
        let store: Record<string, string> = {};
        return {
            getItem: vi.fn((key: string) => store[key] || null),
            setItem: vi.fn((key: string, value: string) => {
                store[key] = value.toString();
            }),
            removeItem: vi.fn((key: string) => {
                delete store[key];
            }),
            clear: vi.fn(() => {
                store = {};
            }),
        };
    })();

    Object.defineProperty(window, 'localStorage', {
        value: localStorageMock,
    });

    beforeEach(() => {
        vi.clearAllMocks();
        localStorageMock.clear();
    });

    describe('register', () => {
        it('should call register endpoint with credentials', async () => {
            const credentials = { email: 'test@example.com', username: 'testuser', password: 'password123' };
            const mockResponse = { data: { id: '1', email: 'test@example.com', username: 'testuser', is_active: true, created_at: 'now' } };

            (api.post as Mock).mockResolvedValue(mockResponse);

            const result = await authService.register(credentials);

            expect(api.post).toHaveBeenCalledWith(API_ENDPOINTS.AUTH.REGISTER, credentials);
            expect(result).toEqual(mockResponse.data);
        });
    });

    describe('login', () => {
        it('should call login endpoint with form data and store tokens', async () => {
            const credentials = { username: 'testuser', password: 'password123' };
            const mockResponse = {
                data: {
                    access_token: 'access123',
                    refresh_token: 'refresh123',
                    token_type: 'bearer'
                }
            };

            (api.post as Mock).mockResolvedValue(mockResponse);

            const result = await authService.login(credentials);

            // Check if post was called with URLSearchParams
            expect(api.post).toHaveBeenCalledWith(
                API_ENDPOINTS.AUTH.LOGIN,
                expect.any(URLSearchParams),
                { headers: { 'Content-Type': 'application/x-www-form-urlencoded' } }
            );

            // Verify form data content
            const callArgs = (api.post as Mock).mock.calls[0];
            const formData = callArgs[1] as URLSearchParams;
            expect(formData.get('username')).toBe(credentials.username);
            expect(formData.get('password')).toBe(credentials.password);

            // Verify tokens stored
            expect(localStorageMock.setItem).toHaveBeenCalledWith(APP_CONFIG.TOKEN_KEY, 'access123');
            expect(localStorageMock.setItem).toHaveBeenCalledWith(APP_CONFIG.REFRESH_TOKEN_KEY, 'refresh123');
            expect(result).toEqual(mockResponse.data);
        });
    });

    describe('logout', () => {
        it('should call logout endpoint and clear tokens', async () => {
            localStorageMock.setItem(APP_CONFIG.REFRESH_TOKEN_KEY, 'refresh123');
            (api.post as Mock).mockResolvedValue({ data: {} });

            await authService.logout();

            expect(api.post).toHaveBeenCalledWith(API_ENDPOINTS.AUTH.LOGOUT, { refresh_token: 'refresh123' });
            expect(localStorageMock.removeItem).toHaveBeenCalledWith(APP_CONFIG.TOKEN_KEY);
            expect(localStorageMock.removeItem).toHaveBeenCalledWith(APP_CONFIG.REFRESH_TOKEN_KEY);
        });

        it('should clear tokens even if api call fails', async () => {
            localStorageMock.setItem(APP_CONFIG.REFRESH_TOKEN_KEY, 'refresh123');
            (api.post as Mock).mockRejectedValue(new Error('Network error'));

            // Should not throw
            await authService.logout();

            expect(localStorageMock.removeItem).toHaveBeenCalledWith(APP_CONFIG.TOKEN_KEY);
            expect(localStorageMock.removeItem).toHaveBeenCalledWith(APP_CONFIG.REFRESH_TOKEN_KEY);
        });
    });

    describe('refreshToken', () => {
        it('should call refresh endpoint and update tokens', async () => {
            localStorageMock.setItem(APP_CONFIG.REFRESH_TOKEN_KEY, 'old_refresh');
            const mockResponse = {
                data: {
                    access_token: 'new_access',
                    refresh_token: 'new_refresh',
                    token_type: 'bearer'
                }
            };
            (api.post as Mock).mockResolvedValue(mockResponse);

            const result = await authService.refreshToken();

            expect(api.post).toHaveBeenCalledWith(API_ENDPOINTS.AUTH.REFRESH, { refresh_token: 'old_refresh' });
            expect(localStorageMock.setItem).toHaveBeenCalledWith(APP_CONFIG.TOKEN_KEY, 'new_access');
            expect(localStorageMock.setItem).toHaveBeenCalledWith(APP_CONFIG.REFRESH_TOKEN_KEY, 'new_refresh');
            expect(result).toEqual(mockResponse.data);
        });

        it('should throw error if no refresh token available', async () => {
            localStorageMock.removeItem(APP_CONFIG.REFRESH_TOKEN_KEY);

            await expect(authService.refreshToken()).rejects.toThrow('No refresh token available');
            expect(api.post).not.toHaveBeenCalled();
        });
    });

    describe('isAuthenticated', () => {
        it('should return true if token exists', () => {
            localStorageMock.setItem(APP_CONFIG.TOKEN_KEY, 'token');
            expect(authService.isAuthenticated()).toBe(true);
        });

        it('should return false if token does not exist', () => {
            localStorageMock.removeItem(APP_CONFIG.TOKEN_KEY);
            expect(authService.isAuthenticated()).toBe(false);
        });
    });
});
