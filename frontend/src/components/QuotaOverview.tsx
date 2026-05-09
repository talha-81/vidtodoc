import { memo } from 'react';
import type { AnalyticsData } from '../types/job';

interface QuotaOverviewProps {
    data: AnalyticsData['quotas'];
    loading?: boolean;
}

interface QuotaCardProps {
    title: string;
    used: number;
    total: number;
    unit: string;
    color: string;
    resetDate: string;
}

const QuotaCard = ({ title, used, total, unit, resetDate }: Omit<QuotaCardProps, 'color'>) => {
    const percentage = Math.min(Math.round((used / total) * 100), 100);

    return (
        <div className="bg-[var(--bg-secondary)] rounded-2xl p-6 border border-[var(--border-color)] shadow-sm hover:shadow-md transition-all duration-300">
            <div className="flex justify-between items-start mb-4">
                <div>
                    <h3 className="text-sm font-bold text-[var(--text-secondary)] uppercase tracking-wider">{title}</h3>
                    <div className="flex items-baseline gap-2 mt-1">
                        <span className="text-3xl font-black text-[var(--text-primary)]">
                            {used.toLocaleString()}
                        </span>
                        <span className="text-[var(--text-secondary)] font-medium">/ {total.toLocaleString()} {unit}</span>
                    </div>
                </div>
                <div className="p-2 rounded-lg bg-[var(--accent-primary)]/10 text-[var(--accent-primary)]">
                    <div className="text-xs font-black">{percentage}%</div>
                </div>
            </div>

            <div className="relative pt-1">
                <div className="overflow-hidden h-3 text-xs flex rounded-full bg-[var(--border-color)]">
                    <div
                        style={{ width: `${percentage}%` }}
                        className="shadow-none flex flex-col text-center whitespace-nowrap text-white justify-center transition-all duration-1000 bg-[var(--accent-primary)]"
                    ></div>
                </div>
            </div>

            <div className="mt-4 flex justify-between items-center text-xs text-[var(--text-secondary)]">
                <span className="font-medium">Resets on: <span className="text-[var(--text-primary)]">{resetDate}</span></span>
                <span className="font-bold">{total - used} {unit} left</span>
            </div>
        </div>
    );
};

const QuotaOverview = memo(({ data, loading = false }: QuotaOverviewProps) => {
    if (loading) {
        return (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {[1, 2].map((i) => (
                    <div key={i} className="bg-[var(--bg-secondary)] rounded-2xl p-6 border border-[var(--border-color)] animate-pulse">
                        <div className="h-4 bg-gray-200 dark:bg-gray-700 rounded w-1/4 mb-4"></div>
                        <div className="h-8 bg-gray-200 dark:bg-gray-700 rounded w-1/2 mb-6"></div>
                        <div className="h-2 bg-gray-200 dark:bg-gray-700 rounded w-full mb-2"></div>
                    </div>
                ))}
            </div>
        );
    }

    const { tutorials } = data;

    return (
        <div className="grid grid-cols-1">
            <QuotaCard
                title="Monthly Credits"
                used={tutorials.used}
                total={tutorials.total}
                unit="Credits"
                resetDate={tutorials.reset_date}
            />
        </div>
    );
});

QuotaOverview.displayName = 'QuotaOverview';

export default QuotaOverview;
