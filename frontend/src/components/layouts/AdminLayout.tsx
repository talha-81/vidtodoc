import { useState } from 'react';
import { Link, Outlet, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../../hooks/useAuth';
import {
    LayoutDashboard,
    Users,
    AlertCircle,
    LogOut,
    Home,
    Menu,
    X
} from 'lucide-react';
import ThemeToggle from '../ThemeToggle';

const navItems = [
    { path: '/admin', icon: LayoutDashboard, label: 'Dashboard' },
    { path: '/admin/users', icon: Users, label: 'Users' },
    { path: '/admin/logs', icon: AlertCircle, label: 'Error Logs' },
];

interface SidebarContentProps {
    currentPath: string;
    onMobileClose: () => void;
    onLogout: () => void;
}

const SidebarContent = ({ currentPath, onMobileClose, onLogout }: SidebarContentProps) => (
    <>
        <div className="p-6 flex items-center justify-between">
            <h1 className="text-2xl font-black text-[var(--accent-primary)]">Admin</h1>
            <button
                onClick={onMobileClose}
                className="md:hidden text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
            >
                <X className="w-6 h-6" />
            </button>
        </div>

        <nav className="flex-1 px-4 space-y-2">
            {navItems.map((item) => {
                const Icon = item.icon;
                const isActive = currentPath === item.path || (item.path !== '/admin' && currentPath.startsWith(item.path));

                return (
                    <Link
                        key={item.path}
                        to={item.path}
                        onClick={onMobileClose}
                        className={`flex items-center px-4 py-3 rounded-lg transition-colors ${isActive
                            ? 'bg-[var(--accent-primary)] text-white'
                            : 'text-[var(--text-secondary)] hover:bg-[var(--bg-secondary)] hover:text-[var(--text-primary)]'
                            }`}
                    >
                        <Icon className="w-5 h-5 mr-3" />
                        <span className="font-medium">{item.label}</span>
                    </Link>
                );
            })}
        </nav>

        <div className="p-4 border-t border-[var(--border-color)] space-y-2">
            <Link
                to="/dashboard"
                onClick={onMobileClose}
                className="flex items-center px-4 py-3 rounded-lg text-[var(--text-secondary)] hover:bg-[var(--bg-secondary)] hover:text-[var(--text-primary)] transition-colors"
            >
                <Home className="w-5 h-5 mr-3" />
                <span className="font-medium">Back to App</span>
            </Link>
            <button
                onClick={onLogout}
                className="w-full flex items-center px-4 py-3 rounded-lg text-red-500 hover:bg-red-50 dark:hover:bg-red-900/10 transition-colors"
            >
                <LogOut className="w-5 h-5 mr-3" />
                <span className="font-medium">Logout</span>
            </button>
        </div>
    </>
);

const AdminLayout = () => {
    const { logout } = useAuth();
    const navigate = useNavigate();
    const location = useLocation();
    const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

    const handleLogout = () => {
        logout();
        navigate('/login');
    };

    return (
        <div className="min-h-screen bg-[var(--bg-primary)] flex font-sans">
            {/* Desktop Sidebar */}
            <aside className="w-64 bg-[var(--bg-card)] border-r border-[var(--border-color)] hidden md:flex flex-col fixed h-full z-30">
                <SidebarContent
                    currentPath={location.pathname}
                    onMobileClose={() => setIsMobileMenuOpen(false)}
                    onLogout={handleLogout}
                />
            </aside>

            {/* Main Content Wrapper */}
            <div className="flex-1 flex flex-col md:pl-64 min-h-screen transition-all">
                {/* Mobile Header */}
                <header className="md:hidden bg-[var(--bg-card)] border-b border-[var(--border-color)] p-4 flex items-center justify-between sticky top-0 z-20 w-full">
                    <div className="flex items-center gap-3">
                        <button
                            onClick={() => setIsMobileMenuOpen(true)}
                            className="text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
                        >
                            <Menu className="w-6 h-6" />
                        </button>
                        <span className="text-lg font-black text-[var(--accent-primary)]">Admin Panel</span>
                    </div>
                    <ThemeToggle />
                </header>

                {/* Mobile Sidebar Overlay */}
                {isMobileMenuOpen && (
                    <div className="fixed inset-0 z-40 md:hidden">
                        <div
                            className="fixed inset-0 bg-black/50 backdrop-blur-sm"
                            onClick={() => setIsMobileMenuOpen(false)}
                        />
                        <aside className="fixed inset-y-0 left-0 w-64 bg-[var(--bg-card)] shadow-2xl flex flex-col animate-in slide-in-from-left duration-200">
                            <SidebarContent
                                currentPath={location.pathname}
                                onMobileClose={() => setIsMobileMenuOpen(false)}
                                onLogout={handleLogout}
                            />
                        </aside>
                    </div>
                )}

                {/* Main Content Area */}
                <main className="flex-1 p-4 md:p-8 overflow-y-auto w-full max-w-[100vw] overflow-x-hidden">
                    <Outlet />
                </main>
            </div>
        </div>
    );
};

export default AdminLayout;
