import { useState, useEffect, useCallback } from 'react';
import { adminService } from '../../services/admin';
import type { User, UserList } from '../../types';
import Button from '../../components/Button';
import Input from '../../components/Input';
import { notification } from '../../services/notification';
import Card from '../../components/Card';

const UsersPage = () => {
    const [userData, setUserData] = useState<UserList | null>(null);
    const [loading, setLoading] = useState(true);
    const [search, setSearch] = useState('');
    const [page, setPage] = useState(1);

    const fetchUsers = useCallback(async () => {
        setLoading(true);
        try {
            const data = await adminService.getUsers(page, 10, search);
            setUserData(data);
        } catch (error) {
            console.error(error);
            notification.error('Failed to load users');
        } finally {
            setLoading(false);
        }
    }, [page, search]);

    useEffect(() => {
        const timeoutId = setTimeout(() => {
            fetchUsers();
        }, 300); // Debounce search
        return () => clearTimeout(timeoutId);
    }, [fetchUsers]);

    const handleStatusUpdate = async (userId: string, isActive: boolean) => {
        try {
            await adminService.updateUserStatus(userId, { is_active: isActive });
            notification.success(`User ${isActive ? 'activated' : 'deactivated'}`);
            // Add a small delay to ensure DB commit is visible in next fetch
            setTimeout(() => {
                fetchUsers();
            }, 800);
        } catch (error) {
            console.error(error);
            notification.error('Failed to update user status');
        }
    };


    return (
        <div className="space-y-6">
            <div className="flex justify-between items-center">
                <h1 className="text-3xl font-black text-[var(--text-primary)]">User Management</h1>
                <div className="w-64">
                    <Input
                        placeholder="Search users..."
                        value={search}
                        onChange={setSearch}
                        className="w-full"
                    />
                </div>
            </div>

            <Card className="overflow-hidden border-none shadow-md">
                <div className="overflow-x-auto">
                    <table className="min-w-full divide-y divide-[var(--border-color)]">
                        <thead className="bg-[var(--bg-secondary)]">
                            <tr>
                                <th className="px-6 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase tracking-wider">User</th>
                                <th className="px-6 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase tracking-wider">Role</th>
                                <th className="px-6 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase tracking-wider">Tier</th>
                                <th className="px-6 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase tracking-wider">Email</th>
                                <th className="px-6 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase tracking-wider">Join Date</th>
                                <th className="px-6 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase tracking-wider">Status</th>
                                <th className="px-6 py-3 text-left text-xs font-medium text-[var(--text-secondary)] uppercase tracking-wider">Actions</th>
                            </tr>
                        </thead>
                        <tbody className="bg-[var(--card-bg)] divide-y divide-[var(--border-color)]">
                            {loading ? (
                                <tr><td colSpan={7} className="p-8 text-center">Loading...</td></tr>
                            ) : userData?.users?.map((user: User) => (
                                <tr key={user.id} className="hover:bg-[var(--bg-secondary)] transition-colors">
                                    <td className="px-6 py-4 whitespace-nowrap">
                                        <div className="flex items-center">
                                            <div className="flex-shrink-0 h-10 w-10 bg-[var(--accent-primary)] rounded-full flex items-center justify-center text-white font-bold">
                                                {(user.username || user.email || '?').charAt(0).toUpperCase()}
                                            </div>
                                            <div className="ml-4">
                                                <div className="text-sm font-medium text-[var(--text-primary)]">{user.username || user.email}</div>
                                            </div>
                                        </div>
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap">
                                        <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${user.is_superuser
                                            ? 'bg-purple-600 text-white border border-purple-600'
                                            : 'bg-[var(--bg-secondary)] text-[var(--text-secondary)] border border-[var(--border-color)]'
                                            }`}>
                                            {user.is_superuser ? 'Admin' : 'User'}
                                        </span>
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap">
                                        <span className={`px-2.5 py-1 inline-flex text-xs leading-5 font-bold rounded-full border ${user.tier === 'pro'
                                            ? 'bg-amber-50 text-amber-700 border-amber-200'
                                            : 'bg-gray-100 text-gray-600 border-gray-200'
                                            }`}>
                                            {user.tier ? user.tier.toUpperCase() : 'FREE'}
                                        </span>
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap text-sm text-[var(--text-secondary)]">{user.email}</td>
                                    <td className="px-6 py-4 whitespace-nowrap text-sm text-[var(--text-secondary)]">
                                        {new Date(user.created_at).toLocaleDateString()}
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap">
                                        <div className="flex items-center">
                                            <span className={`h-2.5 w-2.5 rounded-full mr-2 ${user.is_active ? 'bg-green-500' : 'bg-red-500'}`}></span>
                                            <span className={`text-sm font-medium ${user.is_active ? 'text-green-700' : 'text-red-700'}`}>
                                                {user.is_active ? 'Active' : 'Inactive'}
                                            </span>
                                        </div>
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                                        <div className="flex items-center space-x-3">
                                            <button
                                                onClick={() => handleStatusUpdate(user.id, !user.is_active)}
                                                className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all border ${user.is_active
                                                    ? 'bg-white text-red-600 border-red-200 hover:bg-red-50 hover:border-red-300'
                                                    : 'bg-white text-green-600 border-green-200 hover:bg-green-50 hover:border-green-300'
                                                    }`}
                                            >
                                                {user.is_active ? 'Deactivate' : 'Activate'}
                                            </button>
                                        </div>
                                    </td>
                                </tr>
                            )) || <tr><td colSpan={7} className="p-8 text-center">No users found</td></tr>}
                        </tbody>
                    </table>
                </div>

                {/* Pagination Controls */}
                <div className="bg-[var(--bg-secondary)] px-4 py-3 flex items-center justify-between border-t border-[var(--border-color)] sm:px-6">
                    <div className="flex-1 flex justify-between sm:hidden">
                        <Button onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page === 1}>Previous</Button>
                        <Button onClick={() => setPage(p => p + 1)} disabled={page >= (userData?.pages || 1)}>Next</Button>
                    </div>
                    <div className="hidden sm:flex-1 sm:flex sm:items-center sm:justify-between">
                        <div>
                            <p className="text-sm text-[var(--text-secondary)]">
                                Showing <span className="font-medium">{(page - 1) * (userData?.size || 10) + 1}</span> to <span className="font-medium">{Math.min(page * (userData?.size || 10), userData?.total || 0)}</span> of <span className="font-medium">{userData?.total}</span> results
                            </p>
                        </div>
                        <div>
                            <nav className="relative z-0 inline-flex rounded-md shadow-sm -space-x-px" aria-label="Pagination">
                                <Button
                                    onClick={() => setPage(p => Math.max(1, p - 1))}
                                    disabled={page === 1}
                                    variant="secondary"
                                    className="rounded-l-md rounded-r-none"
                                >
                                    Previous
                                </Button>
                                <Button
                                    onClick={() => setPage(p => p + 1)}
                                    disabled={page >= (userData?.pages || 1)}
                                    variant="secondary"
                                    className="rounded-r-md rounded-l-none"
                                >
                                    Next
                                </Button>
                            </nav>
                        </div>
                    </div>
                </div>
            </Card>
        </div>
    );
};

export default UsersPage;
