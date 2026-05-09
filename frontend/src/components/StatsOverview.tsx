import Skeleton from './Skeleton';
import Card from './Card';
import type { UserStats } from '../types/job';
import Tooltip from './Tooltip';

interface StatsOverviewProps {
    stats: UserStats | null;
    loading?: boolean;
}

const StatsOverview = ({ stats, loading = false }: StatsOverviewProps) => {
    const items = [
        {
            label: 'Total Tutorials',
            value: stats?.total_tutorials ?? 0,
            icon: (
                <svg className="w-6 h-6 text-[var(--accent-primary)]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5s3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                </svg>
            ),
            color: 'border-[var(--accent-primary)]',
            bg: 'bg-[var(--accent-primary)]/10'
        },
        {
            label: 'Processing',
            value: stats?.processing_count ?? 0,
            icon: (
                <svg className="w-6 h-6 text-[var(--success)]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
            ),
            color: 'border-[var(--success)]',
            bg: 'bg-[var(--success)]/10'
        },
        {
            label: 'Time Saved',
            value: `${stats?.time_saved_hours ?? 0}h`,
            icon: (
                <svg className="w-6 h-6 text-[var(--text-secondary)]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
            ),
            color: 'border-[var(--border-color)]',
            bg: 'bg-[var(--text-secondary)]/10'
        }
    ];

    if (loading) {
        return (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
                {[1, 2, 3].map((i) => (
                    <Card key={i} className="p-6">
                        <div className="flex items-center justify-between">
                            <div className="w-full">
                                <Skeleton variant="text" className="w-20 mb-3" />
                                <Skeleton variant="text" className="h-8 w-16" />
                            </div>
                            <Skeleton variant="circle" className="h-12 w-12 ml-4" />
                        </div>
                    </Card>
                ))}
            </div>
        );
    }

    return (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {items.map((item, index) => (
                <Card
                    key={index}
                    className={`p-6 border-b-4 ${item.color} shadow-md hover:shadow-lg transition-all transform hover:-translate-y-1`}
                >
                    <div className="flex items-center justify-between">
                        <div>
                            <div className="flex items-center gap-2 text-[var(--text-secondary)] text-xs font-black uppercase tracking-widest">
                                {item.label}
                                {item.label === 'Time Saved' && (
                                    <Tooltip
                                        content="Estimated hours saved compared to manual transcription and formatting."
                                        placement="top"
                                    />
                                )}
                            </div>
                            <p className="mt-2 text-3xl font-black text-[var(--text-primary)] leading-none tracking-tight">
                                {item.value}
                            </p>
                        </div>
                        <div className={`p-3 rounded-xl ${item.bg}`}>
                            {item.icon}
                        </div>
                    </div>
                </Card>
            ))}
        </div>
    );
};

export default StatsOverview;
