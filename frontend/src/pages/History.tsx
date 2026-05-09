import { Suspense } from 'react';
import HistoryTable from '../components/HistoryTable';

const History = () => {
    return (
        <div className="space-y-6">
            {/* Header */}
            <div>
                <h1 className="text-3xl font-black text-[var(--text-primary)]">
                    Conversion History
                </h1>
                <p className="mt-2 text-sm text-[var(--text-secondary)]">
                    View all your video-to-tutorial conversions
                </p>
            </div>

            {/* History Table */}
            <div className="fade-in">
                <Suspense fallback={<div className="h-96 bg-[var(--bg-secondary)] rounded-2xl animate-pulse" />}>
                    <HistoryTable />
                </Suspense>
            </div>
        </div>
    );
};

export default History;
