import { useState, useEffect, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import {
    PieChart, Pie, Cell, ResponsiveContainer, Tooltip as RechartsTooltip, Legend,
    AreaChart, Area, XAxis, YAxis, CartesianGrid
} from 'recharts';
import { videoService } from '../services/video';
import { useAuth } from '../hooks/useAuth';
import type { UserStats, AnalyticsData } from '../types/job';

const COLORS = ['#1E40AF', '#93C5FD', '#1E293B', '#CBD5E1']; // Navy, Light Blue, Dark Slate, Light Slate

const Dashboard = () => {
    const { user, isAuthenticated } = useAuth();
    const navigate = useNavigate();
    const [stats, setStats] = useState<UserStats | null>(null);
    const [analytics, setAnalytics] = useState<AnalyticsData | null>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        if (!isAuthenticated) return;

        const fetchData = async () => {
            try {
                const [statsData, analyticsData] = await Promise.all([
                    videoService.getUserStats(),
                    videoService.getAnalyticsData()
                ]);
                setStats(statsData);
                setAnalytics(analyticsData);
            } catch (error) {
                console.error('Failed to fetch dashboard data:', error);
            } finally {
                setLoading(false);
            }
        };
        fetchData();
    }, [isAuthenticated]);

    // Mock data for charts (since backend might not provide detailed breakdown yet)
    // In a real scenario, map this from `analytics`
    const usageData = useMemo(() => [
        { name: 'Used', value: analytics?.quotas?.tutorials?.used || 0 },
        { name: 'Remaining', value: analytics?.quotas?.tutorials?.remaining || 0 },
    ], [analytics]);



    const statusData = useMemo(() => [
        { name: 'Completed', value: stats?.total_tutorials || 0 },
        { name: 'Processing', value: stats?.processing_count || 0 },
        { name: 'Failed', value: stats?.failed_count || 0 },
    ], [stats]);

    if (loading) {
        return <div className="p-8"><div className="animate-pulse h-96 bg-gray-100 rounded-2xl"></div></div>;
    }

    return (
        <div className="space-y-8 font-sans transition-colors duration-200">
            {/* Promo Banner for Free Users */}
            {(!analytics?.is_unlimited && (analytics?.quotas?.tutorials?.remaining || 0) <= 900000 && user?.tier !== 'pro' && !user?.is_unlimited) && (
                <div className="bg-gradient-to-r from-blue-600 to-indigo-700 rounded-2xl p-6 text-white shadow-xl shadow-blue-500/20 relative overflow-hidden group">
                    <div className="relative z-10 flex flex-col md:flex-row items-center justify-between gap-6">
                        <div className="flex items-center gap-4">
                            <div className="p-3 bg-white/20 rounded-xl backdrop-blur-md">
                                <svg className="w-8 h-8" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                                </svg>
                            </div>
                            <div>
                                <h3 className="text-xl font-bold">Unlock Unlimited Tutorials</h3>
                                <p className="text-blue-100">Bypass monthly quotas by adding your own OpenRouter API key in settings.</p>
                            </div>
                        </div>
                        <button
                            onClick={() => navigate('/settings')}
                            className="px-6 py-3 bg-white text-blue-600 font-bold rounded-xl hover:bg-blue-50 transition-colors shadow-lg active:scale-95 whitespace-nowrap"
                        >
                            Configure AI
                        </button>
                    </div>
                    {/* Decorative Blobs */}
                    <div className="absolute -top-12 -right-12 w-48 h-48 bg-white/10 rounded-full blur-3xl group-hover:scale-110 transition-transform duration-700"></div>
                </div>
            )}

            {/* Header Card */}
            <div className="bg-[var(--bg-card)] rounded-2xl p-8 shadow-sm border border-[var(--border-color)] flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div>
                    <div className="flex items-center gap-3 mb-2">
                        <div className="p-2 bg-blue-600 rounded-lg">
                            <svg className="w-6 h-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
                            </svg>
                        </div>
                        <h1 className="text-3xl font-bold text-[var(--text-primary)]">Dashboard Overview</h1>
                    </div>
                    <p className="text-gray-500 dark:text-gray-400">Welcome back, <span className="font-semibold text-erpai-navy dark:text-gray-200">{user?.username}</span>. Here's your performance summary.</p>
                </div>
                <button
                    onClick={() => navigate('/create-tutorial')}
                    className="group relative px-6 py-3 rounded-xl font-bold text-white shadow-lg shadow-blue-500/25 transition-all duration-300 hover:shadow-blue-500/40 hover:-translate-y-0.5 overflow-hidden"
                >
                    <div className="absolute inset-0 bg-gradient-to-r from-[var(--accent-primary)] to-blue-600 transition-all duration-300 group-hover:scale-110" />
                    <div className="relative flex items-center gap-2">
                        <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" /></svg>
                        Create New
                    </div>
                </button>
            </div>

            {/* Metrics Cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                <MetricCard
                    title="Total Tutorials"
                    value={stats?.total_tutorials || 0}
                    icon={<svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" /></svg>}
                />
                <MetricCard
                    title="Minutes Generated"
                    value={stats?.total_duration_minutes ? Math.round(stats.total_duration_minutes) : 0}
                    unit="mins"
                    icon={<svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>}
                />
                <MetricCard
                    title="Tutorials Remaining"
                    value={analytics?.is_unlimited || (analytics?.quotas?.tutorials?.remaining || 0) > 900000 ? 'Unlimited' : (analytics?.quotas?.tutorials?.remaining || 0)}
                    icon={<svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 7h6m0 36v-3m-3 3h.01M9 17h.01M9 14h.01M12 14h.01M15 11h.01M12 11h.01M9 11h.01M7 21h10a2 2 0 002-2V5a2 2 0 00-2-2H7a2 2 0 00-2 2v14a2 2 0 002 2z" /></svg>}
                    className={analytics?.is_unlimited || (analytics?.quotas?.tutorials?.remaining || 0) > 900000 ? "border-blue-500 bg-blue-50 dark:bg-blue-900/10 shadow-blue-200" : "border-blue-500 dark:border-blue-500 bg-blue-50 dark:bg-blue-900/10 shadow-blue-200 dark:shadow-blue-900/20"}
                    valueClassName={(!analytics?.is_unlimited && (analytics?.quotas?.tutorials?.remaining || 0) <= 900000 && (analytics?.quotas?.tutorials?.remaining || 0) === 0) ? "text-red-700 dark:text-red-500" : ((analytics?.is_unlimited || (analytics?.quotas?.tutorials?.remaining || 0) > 900000) ? "text-blue-700 dark:text-blue-400" : "")}
                />
                <MetricCard
                    title="Plan Status"
                    value={user?.is_unlimited || analytics?.is_unlimited ? 'CUSTOM' : (user?.tier === 'pro' ? 'PRO' : 'FREE')}
                    icon={<svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 3v4M3 5h4M6 17v4m-2-2h4m5-16l2.286 6.857L21 12l-5.714 2.143L13 21l-2.286-6.857L5 12l5.714-2.143L13 3z" /></svg>}
                />
            </div>

            {/* Analytics Section */}
            <div className="space-y-4">
                <div className="flex items-center gap-2 border-l-4 border-erpai-navy pl-3">
                    <h2 className="text-xl font-bold text-[var(--text-primary)]">Performance Analytics</h2>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <ChartCard title="Tutorial Limit Usage">
                        {analytics?.is_unlimited ? (
                            <div className="flex flex-col items-center justify-center h-full text-center p-4">
                                <div className="w-16 h-16 bg-green-100 dark:bg-green-900/30 text-green-600 rounded-full flex items-center justify-center mb-4">
                                    <svg className="w-8 h-8" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                                    </svg>
                                </div>
                                <h4 className="font-bold text-[var(--text-primary)]">Unlimited Access</h4>
                                <p className="text-xs text-[var(--text-secondary)]">Your custom API key is active. Quotas are bypassed.</p>
                            </div>
                        ) : (
                            <SimplePieChart data={usageData} />
                        )}
                    </ChartCard>
                    <ChartCard title="Generation Status">
                        <SimplePieChart data={statusData} />
                    </ChartCard>

                    <div className="md:col-span-2 bg-[var(--bg-card)] p-6 rounded-2xl shadow-sm border border-[var(--border-color)]">
                        <h3 className="text-lg font-bold text-[var(--text-primary)] mb-6">Activity Overview</h3>
                        <div className="h-64 w-full">
                            <ResponsiveContainer width="100%" height="100%">
                                <AreaChart data={analytics?.usage_trends || []}>
                                    <defs>
                                        <linearGradient id="colorCount" x1="0" y1="0" x2="0" y2="1">
                                            <stop offset="5%" stopColor="#3B82F6" stopOpacity={0.8} />
                                            <stop offset="95%" stopColor="#3B82F6" stopOpacity={0} />
                                        </linearGradient>
                                    </defs>
                                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="var(--border-color)" />
                                    <XAxis
                                        dataKey="date"
                                        stroke="var(--text-secondary)"
                                        fontSize={12}
                                        tickLine={false}
                                        axisLine={false}
                                    />
                                    <YAxis
                                        stroke="var(--text-secondary)"
                                        fontSize={12}
                                        tickLine={false}
                                        axisLine={false}
                                    />
                                    <RechartsTooltip
                                        contentStyle={{ backgroundColor: 'var(--bg-card)', borderColor: 'var(--border-color)', borderRadius: '0.5rem' }}
                                        itemStyle={{ color: 'var(--text-primary)' }}
                                    />
                                    <Area
                                        type="monotone"
                                        dataKey="count"
                                        stroke="#3B82F6"
                                        fillOpacity={1}
                                        fill="url(#colorCount)"
                                        strokeWidth={3}
                                    />
                                </AreaChart>
                            </ResponsiveContainer>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};

interface MetricCardProps {
    title: string;
    value: string | number;
    icon: React.ReactNode;
    unit?: string;
    className?: string;
    valueClassName?: string;
}

const MetricCard = ({ title, value, icon, unit, className = '', valueClassName = '' }: MetricCardProps) => (
    <div className={`bg-[var(--bg-card)] p-6 rounded-2xl shadow-sm border border-[var(--border-color)] hover:shadow-lg transition-all duration-300 hover:-translate-y-1 group ${className}`}>
        <div className="flex justify-between items-start mb-4">
            <h3 className="text-sm font-bold text-gray-400 dark:text-gray-500 uppercase tracking-wider">{title}</h3>
            <div className="p-2 bg-gray-50 dark:bg-gray-700/50 rounded-lg text-gray-400 dark:text-gray-300 group-hover:bg-[var(--accent-primary)] group-hover:text-white transition-colors duration-300">
                {icon}
            </div>
        </div>
        <div className="flex items-baseline gap-1">
            <span className={`text-4xl font-black text-[var(--text-primary)] ${valueClassName}`}>{value}</span>
            {unit && <span className="text-lg font-medium text-gray-400 dark:text-gray-500">{unit}</span>}
        </div>
    </div>
);

interface ChartCardProps {
    title: string;
    children: React.ReactNode;
}

const ChartCard = ({ title, children }: ChartCardProps) => (
    <div className="bg-[var(--bg-card)] p-6 rounded-2xl shadow-sm border border-[var(--border-color)] flex flex-col items-center">
        <h3 className="text-lg font-bold text-[var(--text-primary)] mb-2">{title}</h3>
        <p className="text-xs text-gray-400 dark:text-gray-500 mb-6">Total: 100%</p>
        <div className="w-full h-64">
            {children}
        </div>
    </div>
);

interface ChartDataPoint {
    name: string;
    value: number;
    [key: string]: string | number | undefined;
}

const SimplePieChart = ({ data }: { data: ChartDataPoint[] }) => (
    <ResponsiveContainer width="100%" height="100%">
        <PieChart>
            <Pie
                data={data}
                cx="50%"
                cy="50%"
                innerRadius={60}
                outerRadius={80}
                paddingAngle={5}
                dataKey="value"
            >
                {data.map((_, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
            </Pie>
            <RechartsTooltip />
            <Legend verticalAlign="bottom" height={36} />
        </PieChart>
    </ResponsiveContainer>
);

export default Dashboard;
