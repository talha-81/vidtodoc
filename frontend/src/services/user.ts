import api from '../utils/api';
import { API_ENDPOINTS } from '../constants/api';
import type { User, UserStats, PaginatedResponse, JobHistoryItem } from '../types';
import type { UserProfileUpdate } from '../types';

export const userService = {
    /**
     * Get current user's profile information
     */
    getUserProfile: async (): Promise<User> => {
        const response = await api.get<User>(API_ENDPOINTS.USER.PROFILE);
        return response.data;
    },

    /**
     * Update user profile (username, email)
     */
    updateUserProfile: async (data: UserProfileUpdate): Promise<User> => {
        const response = await api.put<User>(API_ENDPOINTS.USER.PROFILE, data);
        return response.data;
    },

    /**
     * Upgrade user tier
     */
    upgradeTier: async (tier: 'free' | 'pro'): Promise<User> => {
        const response = await api.post<User>(API_ENDPOINTS.USER.UPGRADE, { tier });
        return response.data;
    },

    /**
     * Get user statistics
     */
    getUserStats: async (): Promise<UserStats> => {
        const response = await api.get(API_ENDPOINTS.USER.STATS);
        // Transform backend response to frontend format matching video.ts implementation
        const backendStats = response.data;
        return {
            total_tutorials: backendStats.completed_jobs || 0,
            processing_count: (backendStats.total_jobs || 0) - (backendStats.completed_jobs || 0) - (backendStats.failed_jobs || 0),
            time_saved_hours: Math.round((backendStats.total_video_duration_minutes || 0) / 60 * 10) / 10,
            tokens_used: 0,
            failed_count: backendStats.failed_jobs || 0,
            total_duration_minutes: backendStats.total_video_duration_minutes || 0
        };
    },

    /**
     * Get user job history
     */
    getUserHistory: async (page = 1, size = 10, search = '', sort = 'desc'): Promise<PaginatedResponse<JobHistoryItem>> => {
        const response = await api.get(API_ENDPOINTS.USER.HISTORY, {
            params: { page, size, search, sort }
        });
        return response.data;
    },
};
