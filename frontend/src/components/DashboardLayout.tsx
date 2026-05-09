import { useState, useRef, useEffect } from 'react';
import type { ReactNode } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import NotificationDropdown from './NotificationDropdown';
import ThemeToggle from './ThemeToggle';

interface DashboardLayoutProps {
    children: ReactNode;
}

const Logo = () => (
    <Link to="/dashboard" className="flex items-center gap-1 hover:opacity-80 transition-opacity">
        <span className="text-xl font-bold tracking-tighter text-[var(--accent-primary)]">
            Vid
        </span>
        <span className="text-xl font-bold tracking-tighter text-[var(--text-primary)]">
            2Doc
        </span>
    </Link>
);

const DashboardLayout = ({ children }: DashboardLayoutProps) => {
    const [isSidebarOpen, setIsSidebarOpen] = useState(false);
    const [isProfileOpen, setIsProfileOpen] = useState(false);
    const profileRef = useRef<HTMLDivElement>(null);
    const location = useLocation();
    const navigate = useNavigate();
    const { user, logout } = useAuth();

    useEffect(() => {
        const handleClickOutside = (event: MouseEvent) => {
            if (profileRef.current && !profileRef.current.contains(event.target as Node)) {
                setIsProfileOpen(false);
            }
        };

        document.addEventListener('mousedown', handleClickOutside);
        return () => document.removeEventListener('mousedown', handleClickOutside);
    }, []);

    const handleLogout = async () => {
        try {
            await logout();
        } catch (error) {
            console.error('Logout failed:', error);
        } finally {
            navigate('/login');
        }
    };

    const navItems = [
        {
            path: '/dashboard', label: 'Dashboards', icon: (
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z" />
                </svg>
            )
        },
        // Finance and HR items removed as requested
        {
            path: '/history', label: 'History', icon: (
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
            )
        },
        {
            path: '/settings', label: 'AI Configuration', icon: (
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                </svg>
            )
        }
    ];

    if (user?.is_superuser) {
        navItems.splice(3, 0, {
            path: '/admin',
            label: 'Admin Panel',
            icon: (
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                </svg>
            )
        });
    }



    return (
        <div className="min-h-screen bg-[var(--bg-primary)] flex font-sans transition-colors duration-200">
            {/* Sidebar Desktop */}
            <aside className="hidden md:flex flex-col w-64 bg-[var(--bg-card)] border-r border-[var(--border-color)] fixed h-full z-30 shadow-sm transition-colors duration-200">
                <div className="h-20 flex items-center px-6 border-b border-gray-100 dark:border-gray-700">
                    <Logo />
                </div>

                <nav className="flex-1 py-6 px-3 space-y-1">
                    {navItems.map((item) => {
                        const isActive = location.pathname.startsWith(item.path);
                        return (
                            <Link
                                key={item.path}
                                to={item.path}
                                className={`relative flex items-center px-4 py-3 text-sm font-medium rounded-xl transition-all duration-300 group overflow-hidden ${isActive
                                    ? 'bg-gradient-to-tr from-[var(--accent-primary)] to-blue-600 text-white shadow-lg shadow-blue-500/25 ring-1 ring-white/10'
                                    : 'text-[var(--text-secondary)] hover:bg-blue-50 dark:hover:bg-blue-900/10 hover:text-[var(--accent-primary)]'
                                    }`}
                            >
                                <span className={`mr-3 transition-colors ${isActive ? 'text-white' : 'text-gray-400 group-hover:text-[var(--accent-primary)] dark:group-hover:text-white'}`}>
                                    {item.icon}
                                </span>
                                {item.label}
                                {isActive && (
                                    <span className="ml-auto w-1.5 h-1.5 rounded-full bg-white/50"></span>
                                )}
                            </Link>
                        );
                    })}
                </nav>

                <div className="p-4 border-t border-[var(--border-color)]">
                    <div className={`border rounded-xl p-4 transition-colors duration-200 ${user?.tier === 'pro' || user?.is_unlimited ? 'bg-blue-50/50 border-blue-100 dark:bg-blue-900/10 dark:border-blue-800' : 'bg-[var(--bg-secondary)] border-[var(--border-color)]'}`}>
                        <div className="flex justify-between items-center mb-2">
                            <p className="text-xs font-semibold text-[var(--text-secondary)] uppercase tracking-wider">Current Plan</p>
                            <span className={`px-2 py-0.5 text-[10px] font-bold rounded-full border ${(user?.tier === 'pro' || user?.is_unlimited)
                                ? 'bg-blue-100 text-blue-700 border-blue-200 dark:bg-blue-900/40 dark:text-blue-300 dark:border-blue-800'
                                : 'bg-gray-100 text-gray-600 border-gray-200 dark:bg-gray-800 dark:text-gray-400 dark:border-gray-700'
                                }`}>
                                {(user?.tier === 'pro' ? 'PRO' : (user?.is_unlimited ? 'UNLIMITED' : (user?.tier || 'Free'))).toUpperCase()}
                            </span>
                        </div>
                        <p className="text-xs text-[var(--text-secondary)] mb-3 leading-relaxed">
                            {user?.tier === 'pro' ? 'Enjoy your pro features!' : (user?.is_unlimited ? 'You have unlimited access via custom API key.' : 'Upgrade to Pro or add your API key for unlimited use.')}
                        </p>
                        <div className="flex flex-col gap-2">
                            <Link
                                to={user?.tier === 'pro' ? '/dashboard' : '/settings'}
                                className="w-full inline-flex justify-center items-center py-2 text-xs font-bold text-white bg-gradient-to-r from-[var(--accent-primary)] to-blue-600 rounded-lg shadow-sm hover:shadow-md transition-all active:scale-95"
                            >
                                {user?.tier === 'pro' ? 'View Dashboard' : (user?.is_unlimited ? 'Manage AI' : 'Unlock Unlimited')}
                            </Link>
                            {user?.tier !== 'pro' && !user?.is_unlimited && (
                                <Link
                                    to="/settings?tab=billing"
                                    className="w-full inline-flex justify-center items-center py-2 text-xs font-bold text-[var(--accent-primary)] bg-blue-50 dark:bg-blue-900/20 border border-blue-100 dark:border-blue-800 rounded-lg hover:bg-blue-100 dark:hover:bg-blue-900/30 transition-all"
                                >
                                    Upgrade to Pro
                                </Link>
                            )}
                        </div>
                    </div>
                </div>
            </aside>

            {/* Mobile Sidebar Overlay */}
            {isSidebarOpen && (
                <div
                    className="fixed inset-0 bg-gray-900/50 z-40 md:hidden backdrop-blur-sm"
                    onClick={() => setIsSidebarOpen(false)}
                />
            )}

            {/* Mobile Sidebar */}
            <aside className={`fixed inset-y-0 left-0 z-50 w-64 bg-white dark:bg-gray-800 shadow-2xl transform transition-transform duration-300 ease-in-out md:hidden ${isSidebarOpen ? 'translate-x-0' : '-translate-x-full'}`}>
                <div className="h-20 flex items-center justify-between px-6 border-b border-gray-100 dark:border-gray-700">
                    <Logo />
                    <button onClick={() => setIsSidebarOpen(false)} className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-200">
                        <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                        </svg>
                    </button>
                </div>
                <nav className="flex-1 py-6 px-3 space-y-1">
                    {navItems.map((item) => {
                        const isActive = location.pathname.startsWith(item.path);
                        return (
                            <Link
                                key={item.path}
                                to={item.path}
                                onClick={() => setIsSidebarOpen(false)}
                                className={`flex items-center px-4 py-3 text-sm font-medium rounded-xl transition-all duration-200 ${isActive
                                    ? 'bg-[var(--accent-primary)] text-white shadow-lg shadow-blue-900/10'
                                    : 'text-gray-500 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-gray-700 hover:text-[var(--accent-primary)] dark:hover:text-white'
                                    }`}
                            >
                                <span className={`mr-3 ${isActive ? 'text-white' : 'text-gray-400'}`}>{item.icon}</span>
                                {item.label}
                            </Link>
                        );
                    })}
                </nav>
            </aside>

            {/* Main Content */}
            <div className="flex-1 flex flex-col md:pl-64 min-h-screen transition-all">
                <header className="h-20 bg-[var(--bg-card)] border-b border-[var(--border-color)] flex items-center justify-between px-4 sm:px-8 sticky top-0 z-20 shadow-sm/50 transition-colors duration-200">
                    <div className="flex items-center gap-4">
                        <button
                            onClick={() => setIsSidebarOpen(true)}
                            className="md:hidden text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200"
                        >
                            <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
                            </svg>
                        </button>

                        {/* Breadcrumbs - Mockup */}
                        <div className="hidden sm:flex items-center text-sm text-gray-500 dark:text-gray-400">
                            <Link to="/dashboard" className="hover:text-[var(--accent-primary)] transition-colors">Dashboard</Link>
                            <svg className="w-4 h-4 mx-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                            </svg>
                            <span className="font-semibold text-[var(--accent-secondary)]">{
                                location.pathname === '/dashboard' ? 'Overview' :
                                    location.pathname.split('/')[1]?.charAt(0).toUpperCase() + location.pathname.split('/')[1]?.slice(1)
                            }</span>
                        </div>
                    </div>

                    <div className="flex items-center gap-4">

                        <ThemeToggle />
                        <NotificationDropdown />

                        <div className="h-8 w-px bg-gray-200 dark:bg-gray-700 mx-2 hidden sm:block"></div>

                        <div className="relative" ref={profileRef}>
                            <button
                                onClick={() => setIsProfileOpen(!isProfileOpen)}
                                className="flex items-center gap-3 focus:outline-none group"
                            >
                                <div className="text-right hidden sm:block">
                                    <p className="text-sm font-bold text-[var(--text-primary)] group-hover:text-[var(--accent-primary)] transition-colors">
                                        {user?.username || user?.email?.split('@')[0]}
                                    </p>
                                    <p className="text-xs text-gray-400">{user?.email}</p>
                                </div>
                                <div className="w-10 h-10 rounded-full bg-gradient-to-br from-[var(--accent-primary)] to-indigo-600 text-white flex items-center justify-center font-bold text-lg shadow-lg shadow-blue-500/20 group-hover:scale-105 transition-transform duration-300">
                                    {(user?.username || user?.email)?.charAt(0).toUpperCase()}
                                </div>
                            </button>

                            {isProfileOpen && (
                                <div className="absolute right-0 mt-3 w-64 bg-white dark:bg-gray-800 rounded-xl shadow-xl border border-gray-100 dark:border-gray-700 py-2 z-50 animate-in fade-in zoom-in-95 duration-200">
                                    <div className="px-4 py-3 border-b border-gray-50 dark:border-gray-700 flex items-center gap-3">
                                        <div className="w-10 h-10 rounded-full bg-[var(--accent-primary)] text-white flex items-center justify-center font-bold">
                                            {(user?.username || user?.email)?.charAt(0).toUpperCase()}
                                        </div>
                                        <div className="overflow-hidden">
                                            <p className="text-sm font-bold text-gray-900 dark:text-white truncate">
                                                {user?.username || user?.email?.split('@')[0]}
                                            </p>
                                            <p className="text-xs text-gray-500 dark:text-gray-400 truncate">{user?.email}</p>
                                        </div>
                                    </div>
                                    <div className="py-1">
                                        <Link
                                            to="/settings"
                                            className="block px-4 py-2 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
                                            onClick={() => setIsProfileOpen(false)}
                                        >
                                            Account Settings
                                        </Link>
                                    </div>
                                    <div className="border-t border-gray-50 dark:border-gray-700 pt-1">
                                        <button
                                            onClick={handleLogout}
                                            className="block w-full text-left px-4 py-2 text-sm text-red-600 hover:bg-red-50 dark:hover:bg-red-900/20 transition-colors font-medium"
                                        >
                                            Sign out
                                        </button>
                                    </div>
                                </div>
                            )}
                        </div>
                    </div>
                </header>

                <main className="p-4 sm:p-8 overflow-y-auto">
                    {children}
                </main>
            </div>
        </div>
    );
};

export default DashboardLayout;
