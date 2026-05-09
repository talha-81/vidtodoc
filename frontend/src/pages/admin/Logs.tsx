import { useState, useEffect, useCallback } from 'react';
import { adminService } from '../../services/admin';
import type { ErrorLog } from '../../types';
import Card from '../../components/Card';
import Button from '../../components/Button';
import { notification } from '../../services/notification';
import { AlertCircle, RefreshCw } from 'lucide-react';

const LogsPage = () => {
    const [logs, setLogs] = useState<ErrorLog[]>([]);
    const [loading, setLoading] = useState(true);
    const [level, setLevel] = useState<string>('');

    const fetchLogs = useCallback(async () => {
        setLoading(true);
        try {
            const data = await adminService.getErrorLogs(50, level || undefined);
            setLogs(data);
        } catch (error) {
            console.error(error);
            notification.error('Failed to load error logs');
        } finally {
            setLoading(false);
        }
    }, [level]);

    useEffect(() => {
        fetchLogs();
    }, [fetchLogs]);

    return (
        <div className="space-y-6">
            <div className="flex justify-between items-center">
                <h1 className="text-3xl font-black text-[var(--text-primary)]">System Logs</h1>
                <div className="flex gap-4">
                    <select
                        value={level}
                        onChange={(e) => setLevel(e.target.value)}
                        className="bg-[var(--bg-secondary)] text-[var(--text-primary)] rounded-md border-none px-4 py-2"
                    >
                        <option value="">All Levels</option>
                        <option value="ERROR">Errors Only</option>
                        <option value="WARNING">Warnings</option>
                    </select>
                    <Button onClick={fetchLogs} variant="secondary">
                        <RefreshCw className="w-4 h-4 mr-2" />
                        Refresh
                    </Button>
                </div>
            </div>

            <Card className="overflow-hidden border-none shadow-md">
                <div className="overflow-x-auto">
                    <table className="min-w-full divide-y divide-[var(--border-color)]">
                        <thead className="bg-[var(--bg-secondary)]">
                            <tr>
                                <th className="px-6 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase tracking-wider">Timestamp</th>
                                <th className="px-6 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase tracking-wider">Level</th>
                                <th className="px-6 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase tracking-wider">Logger</th>
                                <th className="px-6 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase tracking-wider">Message</th>
                            </tr>
                        </thead>
                        <tbody className="bg-[var(--card-bg)] divide-y divide-[var(--border-color)]">
                            {loading ? (
                                <tr><td colSpan={4} className="p-8 text-center">Loading logs...</td></tr>
                            ) : logs.length > 0 ? (
                                logs.map((log, index) => (
                                    <tr key={index} className="hover:bg-[var(--bg-secondary)] transition-colors">
                                        <td className="px-6 py-4 whitespace-nowrap text-sm text-[var(--text-secondary)] font-mono">
                                            {log.timestamp}
                                        </td>
                                        <td className="px-6 py-4 whitespace-nowrap">
                                            <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${log.level === 'ERROR' || log.level === 'CRITICAL'
                                                    ? 'bg-red-100 text-red-800'
                                                    : log.level === 'WARNING'
                                                        ? 'bg-yellow-100 text-yellow-800'
                                                        : 'bg-blue-100 text-blue-800'
                                                }`}>
                                                {log.level}
                                            </span>
                                        </td>
                                        <td className="px-6 py-4 whitespace-nowrap text-sm text-[var(--text-secondary)]">
                                            {log.logger_name || 'System'}
                                        </td>
                                        <td className="px-6 py-4 text-sm text-[var(--text-primary)] max-w-xl truncate">
                                            {log.message}
                                        </td>
                                    </tr>
                                ))
                            ) : (
                                <tr>
                                    <td colSpan={4} className="p-12 text-center text-[var(--text-secondary)]">
                                        <AlertCircle className="w-12 h-12 mx-auto mb-4 opacity-50" />
                                        <p>No logs found matching your criteria</p>
                                    </td>
                                </tr>
                            )}
                        </tbody>
                    </table>
                </div>
            </Card>
        </div>
    );
};

export default LogsPage;
