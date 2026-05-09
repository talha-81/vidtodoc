import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { BrowserRouter } from 'react-router-dom';
import Dashboard from '../Dashboard';
import { videoService } from '../../services/video';

// Mock AuthContext
vi.mock('../../hooks/useAuth', () => ({
    useAuth: () => ({
        user: { name: 'Test User' },
        isAuthenticated: true,
    }),
}));

// Mock videoService
vi.mock('../../services/video', () => ({
    videoService: {
        getUserStats: vi.fn(),
    },
}));

// Mock components to simplify testing
vi.mock('../../components/StatsOverview', () => ({
    default: ({ loading }: { loading: boolean }) => (
        <div data-testid="stats-overview">{loading ? 'Loading Stats...' : 'Stats Overview Data'}</div>
    ),
}));
vi.mock('../../components/HistoryTable', () => ({
    default: () => <div data-testid="history-table">History Table Data</div>,
}));
vi.mock('../../components/QuotaOverview', () => ({
    default: () => <div data-testid="quota-overview">Quota Overview Data</div>,
}));
vi.mock('../../components/UsageCharts', () => ({
    default: () => <div data-testid="usage-charts">Usage Charts Data</div>,
}));

// Mock useNavigate
const mockNavigate = vi.fn();
vi.mock('react-router-dom', async () => {
    const actual = await vi.importActual('react-router-dom');
    return {
        ...actual,
        useNavigate: () => mockNavigate,
    };
});

describe('Dashboard Component', () => {
    beforeEach(() => {
        vi.clearAllMocks();
    });

    it('renders dashboard with user name', async () => {
        (videoService.getUserStats as any).mockResolvedValue({
            total_tutorials: 1, history: [{}]
        });

        render(
            <BrowserRouter>
                <Dashboard />
            </BrowserRouter>
        );

        expect(screen.getByText(/Test User/i)).toBeInTheDocument();
        expect(screen.getByText(/My Dashboard/i)).toBeInTheDocument();
    });

    it('fetches and displays stats', async () => {
        const mockStats = { total_tutorials: 5, history: [] };
        (videoService.getUserStats as any).mockResolvedValue(mockStats);

        render(
            <BrowserRouter>
                <Dashboard />
            </BrowserRouter>
        );

        // Wait for stats to load and display
        await waitFor(() => {
            expect(screen.getByText(/Stats Overview Data/i)).toBeInTheDocument();
        });

        expect(videoService.getUserStats).toHaveBeenCalled();
    });

    it('navigates to create tutorial on button click', async () => {
        (videoService.getUserStats as any).mockResolvedValue({
            total_tutorials: 0, history: []
        });

        render(
            <BrowserRouter>
                <Dashboard />
            </BrowserRouter>
        );

        fireEvent.click(screen.getByRole('button', { name: /new tutorial/i }));

        expect(mockNavigate).toHaveBeenCalledWith('/create-tutorial');
    });
});
