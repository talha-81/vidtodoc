import api from '../utils/api';
import type {
    JobStatusResponse,
    TutorialData,
    JobStatus,
    UserStats,
    JobHistoryItem,
    PaginatedResponse,
    AnalyticsData
} from '../types/job';

const VIDEO_API = {
    PROCESS: '/process',
    STATUS: '/status',
    TUTORIAL_DATA: '/tutorial-data',
    DOWNLOAD: '/download-pdf',
    HISTORY: '/user/history',
    STATS: '/user/stats',
    DELETE: '/jobs',
};

// Toggle for testing without backend
const MOCK_MODE = import.meta.env.VITE_USE_MOCK === 'true';

const sleep = (ms: number) => new Promise(resolve => setTimeout(resolve, ms));

// Mock Data Generator
let MOCK_HISTORY: JobHistoryItem[] = Array.from({ length: 25 }, (_, i) => ({
    job_id: `job-${i + 1}`,
    status: i % 10 === 0 ? 'failed' : 'completed',
    video_url: 'https://www.youtube.com/watch?v=dQw4w9WgXcQ',
    video_title: [
        'How to make pasta',
        'React Tutorial for Beginners',
        'TypeScript Deep Dive',
        'Understanding Async/Await',
        'Tailwind CSS Tips',
        'Mastering the Dashboard',
        'AI Vision 101',
        'Advanced Python Patterns',
        'Scaling with Kubernetes',
        'Clean Code Principles'
    ][i % 10],
    progress: 100,
    created_at: new Date(Date.now() - i * 86400000).toISOString(),
    completed_at: new Date(Date.now() - i * 86400000 + 300000).toISOString(),
    thumbnail_url: `https://picsum.photos/seed/job-${i}/200/112`
}));

export const videoService = {
    processVideo: async (url: string): Promise<{ job_id: string; message: string }> => {
        if (MOCK_MODE) {
            await sleep(1000);
            return { job_id: 'mock-job-id', message: 'Processing started (Mock)' };
        }
        const response = await api.post(VIDEO_API.PROCESS, { youtube_url: url });
        return response.data;
    },

    getJobStatus: async (jobId: string): Promise<JobStatusResponse> => {
        if (MOCK_MODE && jobId === 'mock-job-id') {
            const statuses: JobStatus[] = ['pending', 'downloading', 'transcribing', 'structuring', 'generating', 'completed'];
            const now = Date.now();
            const elapsed = Math.floor((now % 12000) / 2000);

            const currentStatus = statuses[elapsed] || 'completed';
            const progress = Math.min(Math.floor((elapsed / (statuses.length - 1)) * 100), 100);

            return {
                job_id: jobId,
                status: currentStatus,
                progress: progress,
                message: `Current: ${currentStatus}`,
                video_title: 'Mock Video Tutorial'
            };
        }
        const response = await api.get(`${VIDEO_API.STATUS}/${jobId}`);
        return response.data;
    },

    getUserStats: async (): Promise<UserStats> => {
        if (MOCK_MODE) {
            await sleep(500);
            return {
                total_tutorials: 42,
                processing_count: 2,
                failed_count: 1,
                total_duration_minutes: 1250,
                time_saved_hours: 15.4,
                tokens_used: 125000
            };
        }
        const response = await api.get(VIDEO_API.STATS);

        // Transform backend response to frontend format
        const backendStats = response.data;
        return {
            total_tutorials: backendStats.completed_jobs || 0,
            processing_count: (backendStats.total_jobs || 0) - (backendStats.completed_jobs || 0) - (backendStats.failed_jobs || 0),
            failed_count: backendStats.failed_jobs || 0,
            total_duration_minutes: backendStats.total_video_duration_minutes || 0,
            time_saved_hours: Math.round((backendStats.total_video_duration_minutes || 0) / 60 * 10) / 10,
            tokens_used: 0  // Not tracked yet, TODO: add token tracking
        };
    },

    getJobHistory: async (page = 1, size = 10, search = '', sort = 'desc'): Promise<PaginatedResponse<JobHistoryItem>> => {
        if (MOCK_MODE) {
            await sleep(800);
            const filtered = MOCK_HISTORY.filter(item =>
                item.video_title?.toLowerCase().includes(search.toLowerCase())
            );

            if (sort === 'asc') {
                filtered.sort((a, b) => new Date(a.created_at || '').getTime() - new Date(b.created_at || '').getTime());
            } else {
                filtered.sort((a, b) => new Date(b.created_at || '').getTime() - new Date(a.created_at || '').getTime());
            }

            const total = filtered.length;
            const pages = Math.ceil(total / size);
            const items = filtered.slice((page - 1) * size, page * size);

            return { items, total, page, size, pages };
        }
        const response = await api.get(VIDEO_API.HISTORY, { params: { page, size, search, sort } });
        return response.data;
    },

    deleteJob: async (jobId: string): Promise<void> => {
        if (MOCK_MODE) {
            await sleep(500);
            MOCK_HISTORY = MOCK_HISTORY.filter(item => item.job_id !== jobId);
            return;
        }
        await api.delete(`${VIDEO_API.DELETE}/${jobId}`);
    },

    getTutorialData: async (jobId: string): Promise<TutorialData> => {
        if (MOCK_MODE) {
            await sleep(800);
            const historyItem = MOCK_HISTORY.find(h => h.job_id === jobId) || { video_title: 'Mock Tutorial' };
            return {
                title: historyItem.video_title || 'Mock Tutorial',
                description: 'A comprehensive guide generated from video content.',
                summary: 'This tutorial covers the core concepts explained in the video.',
                total_steps: 3,
                transcript: 'This is a sample transcript...',
                steps: [
                    {
                        step_number: 1,
                        timestamp: '00:00:10',
                        timestamp_seconds: 10,
                        title: 'Getting Started',
                        description: 'Initial setup and requirements.',
                        image_path: '/placeholder-1.jpg'
                    },
                    {
                        step_number: 2,
                        timestamp: '00:00:45',
                        timestamp_seconds: 45,
                        title: 'Core Concepts',
                        description: 'Detailed explanation of primary features.',
                        image_path: '/placeholder-2.jpg'
                    },
                    {
                        step_number: 3,
                        timestamp: '00:02:00',
                        timestamp_seconds: 120,
                        title: 'Advanced Usage',
                        description: 'Pro tips and optimization techniques.',
                        image_path: '/placeholder-3.jpg'
                    }
                ]
            };
        }
        const response = await api.get(`${VIDEO_API.TUTORIAL_DATA}/${jobId}`);
        return response.data;
    },

    getDownloadUrl: (jobId: string) => {
        // Backend endpoint is /api/download-pdf/{job_id}
        const baseUrl = api.defaults.baseURL?.replace('/api', '') || 'http://localhost:8000';
        return `${baseUrl}${VIDEO_API.DOWNLOAD}/${jobId}`;
    },

    getImageUrl: (imagePath: string) => {
        if (MOCK_MODE && imagePath.startsWith('/placeholder')) {
            return `https://picsum.photos/seed/${imagePath}/800/450`;
        }

        // Image path from backend is like: /jobs/{job_id}/frames/{filename}
        // We need to construct: /api/image/{job_id}/{filename}

        // Extract job_id and filename from path
        const pathMatch = imagePath.match(/\/jobs\/([^/]+)\/frames\/(.+)/);
        if (pathMatch) {
            const [, jobId, filename] = pathMatch;
            const baseUrl = api.defaults.baseURL?.replace('/api', '') || 'http://localhost:8000';
            return `${baseUrl}/api/image/${jobId}/${filename}`;
        }

        // Fallback: if path doesn't match expected format, return as-is with base URL
        const baseUrl = api.defaults.baseURL?.replace('/api', '') || 'http://localhost:8000';
        return `${baseUrl}${imagePath}`;
    },

    getAnalyticsData: async (): Promise<AnalyticsData> => {
        if (MOCK_MODE) {
            await sleep(1000);
            return {
                usage_trends: Array.from({ length: 14 }, (_, i) => ({
                    date: new Date(Date.now() - (13 - i) * 86400000).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
                    count: Math.floor(Math.random() * 10) + 1
                })),
                activity_distribution: [
                    { name: 'Education', value: 45 },
                    { name: 'Gaming', value: 25 },
                    { name: 'Tech', value: 20 },
                    { name: 'Other', value: 10 }
                ],
                quotas: {
                    tutorials: { total: 50, used: 42, remaining: 8, reset_date: '2025-01-01' },
                    tokens: { total: 500000, used: 325000, remaining: 175000, reset_date: '2025-01-01' },
                    duration_minutes: { total: 3000, used: 1250, remaining: 1750, reset_date: '2025-01-01' }
                }
            };
        }
        const response = await api.get('/user/analytics');
        return response.data;
    },

    /**
     * Get generated tutorial HTML
     */
    getTutorialHtml: async (jobId: string): Promise<string> => {
        const response = await api.get<string>(`/tutorial/${jobId}`);
        return response.data;
    },
};
