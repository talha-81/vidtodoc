import { useState, useEffect, useRef } from 'react';
import { videoService } from '../services/video';
import type { JobHistoryItem } from '../types/job';
import { useNavigate } from 'react-router-dom';

const NotificationDropdown = () => {
    const [isOpen, setIsOpen] = useState(false);
    const [notifications, setNotifications] = useState<JobHistoryItem[]>([]);
    const [loading, setLoading] = useState(false);
    const [hasUnread, setHasUnread] = useState(false);
    const dropdownRef = useRef<HTMLDivElement>(null);
    const navigate = useNavigate();

    const fetchNotifications = async () => {
        try {
            setLoading(true);
            const data = await videoService.getJobHistory(1, 5, '', 'desc');
            const recentJobs = data.items;
            setNotifications(recentJobs);

            // Simple unread logic: if any job is completed/failed recently (e.g., last 24h?)
            // For now, let's just show the dot if there are any completed jobs in the top 5
            const hasRecentActivity = recentJobs.some(job => job.status === 'completed' || job.status === 'failed');
            setHasUnread(hasRecentActivity);
        } catch (error) {
            console.error('Failed to fetch notifications:', error);
        } finally {
            setLoading(false);
        }
    };

    const toggleDropdown = () => {
        if (!isOpen) {
            fetchNotifications();
            // Mark as read when opening (so dot goes away next time? or keep it simpler for now)
            setHasUnread(false);
        }
        setIsOpen(!isOpen);
    };

    useEffect(() => {
        // Fetch initial state to set badge
        fetchNotifications();

        const handleClickOutside = (event: MouseEvent) => {
            if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
                setIsOpen(false);
            }
        };

        document.addEventListener('mousedown', handleClickOutside);
        return () => document.removeEventListener('mousedown', handleClickOutside);
    }, []);

    const handleNotificationClick = (job: JobHistoryItem) => {
        setIsOpen(false);
        if (job.status === 'completed') {
            navigate(`/create-tutorial?jobId=${job.job_id}`);
        }
    };

    return (
        <div className="relative" ref={dropdownRef}>
            <button
                onClick={toggleDropdown}
                className="p-2 text-gray-400 hover:text-[var(--accent-primary)] transition-colors relative focus:outline-none"
            >
                {hasUnread && (
                    <span className="absolute top-2 right-2 w-2 h-2 bg-red-500 rounded-full border border-white dark:border-gray-800 animate-pulse"></span>
                )}
                <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
                </svg>
            </button>

            {isOpen && (
                <div className="absolute right-0 mt-3 w-80 bg-[var(--bg-card)] rounded-xl shadow-xl border border-[var(--border-color)] py-2 z-50 animate-in fade-in zoom-in-95 duration-200">
                    <div className="px-4 py-3 border-b border-[var(--border-color)] flex justify-between items-center bg-[var(--bg-primary)]/50">
                        <div>
                            <h3 className="font-semibold text-[var(--text-primary)]">Notifications</h3>
                            <span className="text-xs text-[var(--text-secondary)]">Recent Activity</span>
                        </div>
                        {notifications.length > 0 && (
                            <button
                                onClick={() => setNotifications([])}
                                className="text-xs text-[var(--accent-primary)] hover:text-[var(--accent-hover)] font-medium transition-colors"
                            >
                                Clear all
                            </button>
                        )}
                    </div>

                    <div className="max-h-96 overflow-y-auto">
                        {loading ? (
                            <div className="p-4 text-center text-sm text-[var(--text-secondary)]">
                                Loading...
                            </div>
                        ) : notifications.length > 0 ? (
                            notifications.map((job) => (
                                <button
                                    key={job.job_id}
                                    onClick={() => handleNotificationClick(job)}
                                    className="w-full text-left px-4 py-3 hover:bg-[var(--bg-primary)] transition-colors border-b last:border-0 border-[var(--border-color)] flex items-start gap-3 group"
                                >
                                    <div className={`mt-1 w-2 h-2 rounded-full flex-shrink-0 ${job.status === 'completed' ? 'bg-green-500' :
                                        job.status === 'failed' ? 'bg-red-500' :
                                            'bg-blue-500'
                                        }`}></div>
                                    <div className="flex-1 min-w-0">
                                        <p className="text-sm font-medium text-[var(--text-primary)] truncate">
                                            {job.video_title || 'Untitled Video'}
                                        </p>
                                        <p className="text-xs text-[var(--text-secondary)] mt-0.5">
                                            {job.status === 'completed' ? 'Tutorial ready to view' :
                                                job.status === 'failed' ? 'Processing failed' :
                                                    'Processing in progress...'}
                                        </p>
                                        {job.created_at && (
                                            <p className="text-[10px] text-gray-400 mt-1">
                                                {new Date(job.created_at).toLocaleDateString()}
                                            </p>
                                        )}
                                    </div>
                                    {job.status === 'completed' && (
                                        <svg className="w-4 h-4 text-gray-300 group-hover:text-[var(--accent-primary)]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                                        </svg>
                                    )}
                                </button>
                            ))
                        ) : (
                            <div className="p-8 text-center">
                                <p className="text-sm text-[var(--text-secondary)]">No notifications yet</p>
                            </div>
                        )}
                    </div>
                </div>
            )}
        </div>
    );
};

export default NotificationDropdown;
