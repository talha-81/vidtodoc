import { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import Skeleton from './Skeleton';
import { videoService } from '../services/video';
import type { JobHistoryItem, PaginatedResponse } from '../types/job';
import { useAuth } from '../hooks/useAuth';
import Card from './Card';
import Button from './Button';
import Modal from './Modal';

interface HistoryTableProps {
    onView?: (jobId: string) => void;
    refreshTrigger?: number;
    onDeleted?: () => void;
}

const HistoryTable = ({ onView, refreshTrigger = 0, onDeleted }: HistoryTableProps) => {
    const navigate = useNavigate();
    const { isAuthenticated } = useAuth();
    const [data, setData] = useState<PaginatedResponse<JobHistoryItem> | null>(null);
    const [loading, setLoading] = useState(true);
    const [page, setPage] = useState(1);
    const [search, setSearch] = useState('');
    const [sort, setSort] = useState<'asc' | 'desc'>('desc');

    // Deletion states
    const [deleteId, setDeleteId] = useState<string | null>(null);
    const [deleting, setDeleting] = useState(false);

    // Handle view action with default navigation
    const handleView = (jobId: string) => {
        if (onView) {
            onView(jobId);
        } else {
            // Default behavior: navigate to create-tutorial with jobId param
            navigate(`/create-tutorial?jobId=${jobId}`);
        }
    };

    const fetchHistory = useCallback(async () => {
        if (!isAuthenticated) return;
        setLoading(true);
        try {
            const result = await videoService.getJobHistory(page, 10, search, sort);
            setData(result);
        } catch (error) {
            console.error('Failed to fetch history:', error);
        } finally {
            setLoading(false);
        }
    }, [page, search, sort, isAuthenticated]);

    useEffect(() => {
        if (!isAuthenticated) return;
        fetchHistory();
    }, [fetchHistory, refreshTrigger, isAuthenticated]);

    const getStatusBadge = (status: string) => {
        switch (status) {
            case 'completed':
                return (
                    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-bold bg-green-100 text-green-700 border border-green-200">
                        <span className="w-1.5 h-1.5 mr-1.5 rounded-full bg-green-500"></span>
                        Completed
                    </span>
                );
            case 'failed':
                return (
                    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-bold bg-red-100 text-red-700 border border-red-200">
                        <span className="w-1.5 h-1.5 mr-1.5 rounded-full bg-red-500"></span>
                        Failed
                    </span>
                );
            default:
                return (
                    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-bold bg-blue-100 text-blue-700 border border-blue-200">
                        <span className="w-1.5 h-1.5 mr-1.5 rounded-full bg-blue-500 animate-pulse"></span>
                        Processing
                    </span>
                );
        }
    };

    const formatDate = (dateStr?: string) => {
        if (!dateStr) return 'N/A';
        return new Date(dateStr).toLocaleDateString('en-US', {
            month: 'short',
            day: 'numeric',
            year: 'numeric'
        });
    };

    return (
        <Card className="shadow-xl border border-[var(--border-color)] overflow-hidden">
            <div className="p-4 sm:p-6 border-b border-[var(--border-color)] flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
                <h3 className="text-xl font-bold text-[var(--text-primary)]">Conversion History</h3>

                <div className="relative w-full sm:w-64">
                    <input
                        type="text"
                        placeholder="Search tutorials..."
                        className="w-full pl-10 pr-4 py-2 bg-[var(--bg-secondary)] border border-[var(--border-color)] dark:border-slate-600 rounded-xl text-[var(--text-primary)] placeholder-[var(--text-secondary)] focus:ring-2 focus:ring-[var(--accent-primary)] focus:border-transparent transition-all outline-none"
                        value={search}
                        onChange={(e) => setSearch(e.target.value)}
                    />
                    <svg className="w-5 h-5 text-[var(--text-secondary)] absolute left-3 top-2.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                    </svg>
                </div>
            </div>

            <div className="overflow-x-auto">
                <table className="w-full text-left min-w-[800px]">
                    <thead className="bg-[var(--bg-secondary)] border-b border-[var(--border-color)] text-xs uppercase font-black text-[var(--text-secondary)] tracking-wider">
                        <tr>
                            <th className="px-6 py-4 w-16 whitespace-nowrap">#</th>
                            <th className="px-6 py-4 whitespace-nowrap">Video Tutorial</th>
                            <th className="px-6 py-4 cursor-pointer hover:text-[var(--accent-primary)] transition-colors whitespace-nowrap" onClick={() => setSort(sort === 'desc' ? 'asc' : 'desc')}>
                                Date {sort === 'desc' ? '↓' : '↑'}
                            </th>
                            <th className="px-6 py-4 whitespace-nowrap">Status</th>
                            <th className="px-6 py-4 text-right whitespace-nowrap">Actions</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-[var(--border-color)]">
                        {loading && !data ? (
                            Array.from({ length: 5 }).map((_, i) => (
                                <tr key={i}>
                                    <td className="px-6 py-4"><Skeleton variant="text" className="w-8" /></td>
                                    <td className="px-6 py-4">
                                        <div className="flex items-center gap-3">
                                            <Skeleton variant="text" className="w-48" />
                                        </div>
                                    </td>
                                    <td className="px-6 py-4"><Skeleton variant="text" className="w-24" /></td>
                                    <td className="px-6 py-4"><Skeleton variant="rect" className="w-20 h-6 rounded-full" /></td>
                                    <td className="px-6 py-4 text-right"><Skeleton variant="rect" className="w-16 h-8 ml-auto" /></td>
                                </tr>
                            ))
                        ) : data?.items.length === 0 ? (
                            <tr>
                                <td colSpan={5} className="py-12">
                                    <div className="sticky left-0 w-full px-6 text-center text-[var(--text-secondary)] font-medium">
                                        No tutorials found matching your search.
                                    </div>
                                </td>
                            </tr>
                        ) : (
                            data?.items.map((item, index) => (
                                <tr key={item.job_id} className="hover:bg-[var(--bg-secondary)] transition-colors group">
                                    <td className="px-6 py-4 text-sm text-[var(--text-secondary)] font-medium whitespace-nowrap">
                                        {(data.page - 1) * data.size + index + 1}
                                    </td>
                                    <td className="px-6 py-4">
                                        <div className="flex items-center gap-3">
                                            <span className="font-bold text-[var(--text-primary)] group-hover:text-[var(--accent-primary)] transition-colors line-clamp-1 min-w-[200px]">
                                                {item.video_title}
                                            </span>
                                        </div>
                                    </td>
                                    <td className="px-6 py-4 text-sm text-[var(--text-secondary)] whitespace-nowrap">
                                        {formatDate(item.created_at)}
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap">
                                        {getStatusBadge(item.status)}
                                    </td>
                                    <td className="px-6 py-4 text-right whitespace-nowrap">
                                        <div className="flex justify-end gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                                            {item.status === 'completed' && (
                                                <Button
                                                    variant="secondary"
                                                    outline
                                                    className="px-3 py-1 text-xs"
                                                    onClick={() => handleView(item.job_id)}
                                                >
                                                    View
                                                </Button>
                                            )}
                                            <button
                                                className="p-1.5 text-gray-400 hover:text-red-600 dark:hover:text-red-400 transition-colors"
                                                title="Delete"
                                                onClick={() => setDeleteId(item.job_id)}
                                            >
                                                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                                                </svg>
                                            </button>
                                        </div>
                                    </td>
                                </tr>
                            ))
                        )}
                    </tbody>
                </table>
            </div>

            {data && data.pages > 1 && (
                <div className="p-6 border-t border-[var(--border-color)] flex items-center justify-between">
                    <p className="text-sm text-[var(--text-secondary)] font-medium">
                        Showing <span className="text-[var(--text-primary)]">{(data.page - 1) * data.size + 1}</span> to{' '}
                        <span className="text-[var(--text-primary)]">{Math.min(data.page * data.size, data.total)}</span> of{' '}
                        <span className="text-[var(--text-primary)]">{data.total}</span> results
                    </p>
                    <div className="flex gap-2">
                        <Button
                            variant="secondary"
                            className="px-3 py-1"
                            disabled={page === 1}
                            onClick={() => setPage(page - 1)}
                        >
                            Previous
                        </Button>
                        <Button
                            variant="secondary"
                            className="px-3 py-1"
                            disabled={page === data.pages}
                            onClick={() => setPage(page + 1)}
                        >
                            Next
                        </Button>
                    </div>
                </div>
            )}

            {/* Delete Confirmation Modal */}
            <Modal
                isOpen={!!deleteId}
                onClose={() => !deleting && setDeleteId(null)}
                size="sm"
            >
                <div className="flex flex-col items-center text-center p-2">
                    {/* Warning Icon */}
                    <div className="w-16 h-16 bg-red-100 dark:bg-red-900/30 rounded-full flex items-center justify-center mb-6 text-red-600 dark:text-red-400">
                        <svg className="w-8 h-8" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                        </svg>
                    </div>

                    <h3 className="text-2xl font-black text-[var(--text-primary)] mb-2">
                        Delete Tutorial?
                    </h3>

                    <p className="text-[var(--text-secondary)] mb-8 max-w-xs mx-auto">
                        This will permanently remove the tutorial and all generated assets. This action cannot be undone.
                    </p>

                    <div className="flex gap-3 w-full">
                        <Button
                            variant="secondary"
                            onClick={() => setDeleteId(null)}
                            disabled={deleting}
                            className="flex-1 justify-center"
                        >
                            Cancel
                        </Button>
                        <Button
                            variant="danger"
                            onClick={async () => {
                                if (!deleteId) return;
                                setDeleting(true);
                                try {
                                    await videoService.deleteJob(deleteId);
                                    setDeleteId(null);
                                    fetchHistory();
                                    onDeleted?.();
                                } catch (error) {
                                    console.error('Delete failed:', error);
                                } finally {
                                    setDeleting(false);
                                }
                            }}
                            loading={deleting}
                            className="flex-1 justify-center shadow-lg shadow-red-500/30 hover:shadow-red-500/50"
                        >
                            Delete
                        </Button>
                    </div>
                </div>
            </Modal>
        </Card>
    );
};

export default HistoryTable;
