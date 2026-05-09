import { describe, it, expect, vi, beforeEach } from 'vitest';
import { videoService } from '../video';
vi.mock('axios', () => {
    const mockAxiosInstance = {
        interceptors: {
            request: { use: vi.fn(), eject: vi.fn() },
            response: { use: vi.fn(), eject: vi.fn() }
        },
        get: vi.fn(),
        post: vi.fn(),
        defaults: { baseURL: '' }
    };
    return {
        default: {
            create: vi.fn(() => mockAxiosInstance),
        },
    };
});
import axios from 'axios';
const mockedAxios = axios.create() as any;

describe('videoService', () => {
    beforeEach(() => {
        vi.resetAllMocks();
        // Setup default mocks for localStorage
        Object.defineProperty(window, 'localStorage', {
            value: {
                getItem: vi.fn(() => 'mock-token'),
                setItem: vi.fn(),
                removeItem: vi.fn(),
            },
            writable: true,
        });
    });

    it('processVideo calls correct API endpoint', async () => {
        const mockResponse = { data: { id: 'job-123', status: 'processing' } };
        mockedAxios.post.mockResolvedValueOnce(mockResponse);

        const result = await videoService.processVideo('https://youtube.com/watch?v=123');

        expect(mockedAxios.post).toHaveBeenCalledWith(
            '/process',
            { youtube_url: 'https://youtube.com/watch?v=123' },
        );
        expect(result).toEqual(mockResponse.data);
    });

    it('processVideo handles errors', async () => {
        const errorMessage = 'Invalid URL';
        mockedAxios.post.mockRejectedValueOnce(new Error(errorMessage));

        await expect(videoService.processVideo('bad-url')).rejects.toThrow(errorMessage);
    });

    it('getJobStatus returns status data', async () => {
        const mockResponse = { data: { id: 'job-123', status: 'completed' } };
        mockedAxios.get.mockResolvedValueOnce(mockResponse);

        const result = await videoService.getJobStatus('job-123');

        expect(mockedAxios.get).toHaveBeenCalledWith(
            '/status/job-123',
        );
        expect(result).toEqual(mockResponse.data);
    });

    it('getUserStats returns stats', async () => {
        const mockResponse = {
            data: {
                total_tutorials: 5,
                total_processing_time: 120,
                history: []
            }
        };
        mockedAxios.get.mockResolvedValueOnce(mockResponse);

        const result = await videoService.getUserStats();

        expect(mockedAxios.get).toHaveBeenCalledWith(
            '/user/stats',
        );
        expect(result).toEqual(mockResponse.data);
    });
});
