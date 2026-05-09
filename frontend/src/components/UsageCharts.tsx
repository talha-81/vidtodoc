import { memo } from 'react';
import {
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    ResponsiveContainer,
    AreaChart,
    Area,
    Cell,
    PieChart,
    Pie
} from 'recharts';
import type { AnalyticsData } from '../types/job';

interface UsageChartsProps {
    data: AnalyticsData;
    loading?: boolean;
}

const UsageCharts = memo(({ data, loading = false }: UsageChartsProps) => {
    if (loading) {
        return (
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                <div className="lg:col-span-2 bg-[var(--bg-secondary)] rounded-2xl p-6 border border-[var(--border-color)] h-80 animate-pulse"></div>
                <div className="bg-[var(--bg-secondary)] rounded-2xl p-6 border border-[var(--border-color)] h-80 animate-pulse"></div>
            </div>
        );
    }

    const COLORS = ['#10b981', '#8b5cf6', '#f59e0b', '#ec4899']; // Emerald, Violet, Amber, Pink

    const CustomTooltip = ({ active, payload, label }: any) => {
        if (active && payload && payload.length) {
            return (
                <div className="bg-[var(--bg-secondary)] p-3 border border-[var(--border-color)] rounded-xl shadow-xl backdrop-blur-md">
                    <p className="text-xs font-bold text-[var(--text-secondary)] mb-1">{label}</p>
                    <p className="text-sm font-black text-[var(--accent-primary)]">
                        {payload[0].value} Tutorials
                    </p>
                </div>
            );
        }
        return null;
    };

    return (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Trends Chart */}
            <div className="lg:col-span-2 bg-[var(--bg-secondary)] rounded-2xl p-6 border border-[var(--border-color)] shadow-sm">
                <div className="flex justify-between items-center mb-6">
                    <div>
                        <h3 className="text-lg font-black text-[var(--text-primary)]">Generation Trends</h3>
                        <p className="text-sm text-[var(--text-secondary)]">Tutorials generated over the last 14 days</p>
                    </div>
                </div>

                <div className="h-64 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                        <AreaChart data={data.usage_trends}>
                            <defs>
                                <linearGradient id="colorCount" x1="0" y1="0" x2="0" y2="1">
                                    <stop offset="5%" stopColor="#10b981" stopOpacity={0.3} />
                                    <stop offset="95%" stopColor="#10b981" stopOpacity={0} />
                                </linearGradient>
                            </defs>
                            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="rgba(255,255,255,0.05)" />
                            <XAxis
                                dataKey="date"
                                axisLine={false}
                                tickLine={false}
                                tick={{ fill: 'var(--text-secondary)', fontSize: 12 }}
                                dy={10}
                            />
                            <YAxis
                                axisLine={false}
                                tickLine={false}
                                tick={{ fill: 'var(--text-secondary)', fontSize: 12 }}
                            />
                            <Tooltip content={<CustomTooltip />} cursor={{ stroke: '#10b981', strokeWidth: 2 }} />
                            <Area
                                type="monotone"
                                dataKey="count"
                                stroke="#10b981"
                                strokeWidth={3}
                                fillOpacity={1}
                                fill="url(#colorCount)"
                                animationDuration={1500}
                            />
                        </AreaChart>
                    </ResponsiveContainer>
                </div>
            </div>

            {/* Distribution Chart */}
            <div className="bg-[var(--bg-secondary)] rounded-2xl p-6 border border-[var(--border-color)] shadow-sm">
                <h3 className="text-lg font-black text-[var(--text-primary)] mb-6">Content Categories</h3>

                <div className="h-48 w-full mb-4">
                    <ResponsiveContainer width="100%" height="100%">
                        <PieChart>
                            <Pie
                                data={data.activity_distribution}
                                cx="50%"
                                cy="50%"
                                innerRadius={60}
                                outerRadius={80}
                                paddingAngle={5}
                                dataKey="value"
                                animationDuration={1000}
                            >
                                {data.activity_distribution.map((_, index) => (
                                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                                ))}
                            </Pie>
                            <Tooltip />
                        </PieChart>
                    </ResponsiveContainer>
                </div>

                <div className="space-y-3">
                    {data.activity_distribution.map((item, index) => (
                        <div key={item.name} className="flex items-center justify-between">
                            <div className="flex items-center gap-2">
                                <div className="w-3 h-3 rounded-full" style={{ backgroundColor: COLORS[index % COLORS.length] }}></div>
                                <span className="text-sm font-medium text-[var(--text-primary)]">{item.name}</span>
                            </div>
                            <span className="text-sm font-bold text-[var(--text-secondary)]">{item.value}%</span>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    );
});

UsageCharts.displayName = 'UsageCharts';

export default UsageCharts;
