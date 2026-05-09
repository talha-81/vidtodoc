import { useEffect, useState, useCallback } from 'react';
import { adminService } from '../../services/admin';
import { useAuth } from '../../hooks/useAuth';
import type { SystemMetrics } from '../../types';
import Card from '../../components/Card';
import {
    Users,
    Video,
    AlertTriangle,
    Activity,
    type LucideIcon
} from 'lucide-react';
import { notification } from '../../services/notification';

const AdminDashboard = () => {
    const { isAuthenticated } = useAuth();
    const [metrics, setMetrics] = useState<SystemMetrics | null>(null);
    const [loading, setLoading] = useState(true);
    const [period, setPeriod] = useState('all'); // 'today', 'week', 'month', 'all'

    const fetchMetrics = useCallback(async () => {
        if (!isAuthenticated) return;
        try {
            const data = await adminService.getSystemMetrics(period);
            setMetrics(data);
        } catch (error) {
            console.error(error);
            notification.error('Failed to load system metrics');
        } finally {
            setLoading(false);
        }
    }, [period, isAuthenticated]);

    useEffect(() => {
        if (!isAuthenticated) return;
        setLoading(true);
        fetchMetrics();
        const interval = setInterval(fetchMetrics, 30000); // Refresh every 30s
        return () => clearInterval(interval);
    }, [fetchMetrics, isAuthenticated]);

    if (loading && !metrics) {
        return <div className="p-8 text-center text-[var(--text-secondary)]">
            <div className="animate-pulse space-y-4">
                <div className="h-8 w-48 bg-gray-200 rounded mx-auto mb-8"></div>
                <div className="grid grid-cols-4 gap-6">
                    {[1, 2, 3, 4].map(i => <div key={i} className="h-32 bg-gray-100 rounded-xl"></div>)}
                </div>
            </div>
        </div>;
    }

    if (!metrics) return null;

    const periods = [
        { id: 'today', label: 'Today' },
        { id: 'week', label: '1 Week' },
        { id: 'month', label: '1 Month' },
        { id: 'all', label: 'Overall' }
    ];

    return (
        <div className="space-y-6">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                <h1 className="text-3xl font-black text-[var(--text-primary)]">System Overview</h1>

                <div className="flex bg-[var(--bg-secondary)] p-1 rounded-lg overflow-x-auto max-w-full">
                    {periods.map((p) => (
                        <button
                            key={p.id}
                            onClick={() => setPeriod(p.id)}
                            className={`px-4 py-1.5 text-sm font-bold rounded-md transition-all whitespace-nowrap ${period === p.id
                                ? 'bg-[var(--bg-primary)] text-[var(--accent-primary)] shadow-sm'
                                : 'text-[var(--text-secondary)] hover:text-[var(--text-primary)]'
                                }`}
                        >
                            {p.label}
                        </button>
                    ))}
                </div>
            </div>

            {/* Metrics Grid */}
            <div className={`grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 transition-opacity ${loading ? 'opacity-50' : 'opacity-100'}`}>
                <MetricCard
                    title="Total Users"
                    value={metrics.total_users}
                    subValue={`${metrics.daily_active_users} active today`}
                    icon={Users}
                    color="text-blue-500"
                />
                <MetricCard
                    title="Total Jobs"
                    value={metrics.total_jobs}
                    subValue={`${metrics.queue_status.pending} pending`}
                    icon={Video}
                    color="text-purple-500"
                />
                <MetricCard
                    title="Processed Videos"
                    value={metrics.total_videos_processed}
                    subValue={`${Math.round(metrics.total_duration_minutes / 60)} hours total`}
                    icon={Activity}
                    color="text-emerald-500"
                />
                <MetricCard
                    title="Errors"
                    value={metrics.total_errors}
                    subValue={`${metrics.queue_status.failed} failed jobs`}
                    icon={AlertTriangle}
                    color="text-red-500"
                />
            </div>

            {/* Queue Status */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <Card className="p-6">
                    <h3 className="text-lg font-bold mb-4">Queue Status</h3>
                    <div className="space-y-4">
                        <QueueItem label="Pending" value={metrics.queue_status.pending} color="bg-yellow-500" />
                        <QueueItem label="Processing" value={metrics.queue_status.processing} color="bg-blue-500" />
                        <QueueItem label="Completed" value={metrics.queue_status.completed} color="bg-green-500" />
                        <QueueItem label="Failed" value={metrics.queue_status.failed} color="bg-red-500" />
                    </div>
                </Card>
            </div>
        </div>
    );
};

interface MetricCardProps {
    title: string;
    value: number | string;
    subValue?: string;
    icon: LucideIcon;
    color: string;
}

const MetricCard = ({ title, value, subValue, icon: Icon, color }: MetricCardProps) => (
    <Card className="p-6 border-none shadow-md">
        <div className="flex items-center justify-between">
            <div>
                <p className="text-sm font-medium text-[var(--text-secondary)]">{title}</p>
                <p className="text-2xl font-bold mt-1 text-[var(--text-primary)]">{value}</p>
                {subValue && <p className="text-xs text-[var(--text-secondary)] mt-1">{subValue}</p>}
            </div>
            <div className={`p-3 rounded-full bg-opacity-10 ${color.replace('text-', 'bg-')}`}>
                <Icon className={`w-6 h-6 ${color}`} />
            </div>
        </div>
    </Card>
);

const QueueItem = ({ label, value, color }: { label: string; value: number; color: string }) => (
    <div className="flex items-center justify-between">
        <div className="flex items-center">
            <div className={`w-3 h-3 rounded-full mr-3 ${color}`} />
            <span className="text-[var(--text-secondary)]">{label}</span>
        </div>
        <span className="font-bold text-[var(--text-primary)]">{value}</span>
    </div>
);

export default AdminDashboard;
