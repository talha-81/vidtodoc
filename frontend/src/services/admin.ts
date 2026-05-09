import api from '../utils/api';
import { API_ENDPOINTS } from '../constants/api';
import type {
    User,
    UserList,
    SystemMetrics,
    QueueStatus,
    ErrorLog
} from '../types';

export const adminService = {
    /**
     * Get paginated list of users
     */
    getUsers: async (page = 1, size = 10, search = ''): Promise<UserList> => {
        const response = await api.get<UserList>(API_ENDPOINTS.ADMIN.USERS, {
            params: { page, size, search }
        });
        return response.data;
    },

    /**
     * Get user details by ID
     */
    getUserDetail: async (userId: string): Promise<User> => {
        const response = await api.get<User>(`${API_ENDPOINTS.ADMIN.USERS}/${userId}`);
        return response.data;
    },

    /**
     * Update user status (active/superuser)
     */
    updateUserStatus: async (userId: string, data: { is_active?: boolean; is_superuser?: boolean }): Promise<User> => {
        const response = await api.put<User>(`${API_ENDPOINTS.ADMIN.USERS}/${userId}`, data);
        return response.data;
    },


    /**
     * Get system-wide metrics
     */
    getSystemMetrics: async (period = 'all'): Promise<SystemMetrics> => {
        const response = await api.get<SystemMetrics>(API_ENDPOINTS.ADMIN.METRICS, {
            params: { period }
        });
        return response.data;
    },

    /**
     * Get current queue status
     */
    getQueueStatus: async (): Promise<QueueStatus> => {
        const response = await api.get<QueueStatus>(API_ENDPOINTS.ADMIN.QUEUE_STATUS);
        return response.data;
    },

    /**
     * Check backend health
     */
    getHealth: async (): Promise<{ status: string }> => {
        const response = await api.get<{ status: string }>(API_ENDPOINTS.ADMIN.HEALTH);
        return response.data;
    },

    /**
     * Trigger manual token cleanup
     */
    cleanupTokens: async (): Promise<{ message: string; deleted_count: number }> => {
        const response = await api.post(API_ENDPOINTS.ADMIN.CLEANUP_TOKENS);
        return response.data;
    },

    /**
     * Get system error logs
     */
    getErrorLogs: async (limit = 50, level?: string): Promise<ErrorLog[]> => {
        const response = await api.get<ErrorLog[]>(API_ENDPOINTS.ADMIN.ERRORS, {
            params: { limit, level }
        });
        return response.data;
    },
};
