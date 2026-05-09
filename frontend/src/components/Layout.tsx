import { useState, useRef, useEffect } from 'react';
import type { ReactNode } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import Button from './Button';
import logo from '../assets/logo.png';
import ThemeToggle from './ThemeToggle';

interface LayoutProps {
    children: ReactNode;
}

const Layout = ({ children }: LayoutProps) => {
    const location = useLocation();
    const { isAuthenticated, logout, user } = useAuth();
    const [isProfileOpen, setIsProfileOpen] = useState(false);
    const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
    const profileRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        const handleClickOutside = (event: MouseEvent) => {
            if (profileRef.current && !profileRef.current.contains(event.target as Node)) {
                setIsProfileOpen(false);
            }
        };

        document.addEventListener('mousedown', handleClickOutside);
        return () => document.removeEventListener('mousedown', handleClickOutside);
    }, []);

    const navItems = [
        { path: '/', label: 'Home' },
        { path: '/pricing', label: 'Pricing' },
        { path: '/contact', label: 'Contact' },
        { path: '/about', label: 'About' },
    ];

    return (
        <div className="min-h-screen bg-[var(--bg-primary)] text-[var(--text-primary)] transition-colors duration-300 flex flex-col">
            {/* Header */}
            <header className="bg-[var(--bg-primary)]/80 backdrop-blur-md border-b border-[var(--border-color)] sticky top-0 z-50">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div className="flex justify-between items-center h-16">
                        {/* Logo */}
                        <Link to="/" className="flex items-center group gap-2">
                            <img src={logo} alt="Vid2Doc Logo" className="h-10 w-auto" />
                            <span className="text-2xl font-black text-[var(--accent-primary)] tracking-tight">Vid2Doc</span>
                        </Link>

                        {/* Navigation */}
                        <div className="flex items-center gap-8">
                            <nav className="hidden md:flex gap-8">
                                {navItems.map((item) => (
                                    <Link
                                        key={item.path}
                                        to={item.path}
                                        className={`text-sm font-semibold transition-all ${location.pathname === item.path
                                            ? 'text-[var(--accent-primary)]'
                                            : 'text-gray-500 hover:text-[var(--accent-primary)]'
                                            }`}
                                    >
                                        {item.label}
                                    </Link>
                                ))}
                            </nav>

                            <div className="flex items-center gap-4">
                                <ThemeToggle />
                                {isAuthenticated ? (
                                    <div className="relative" ref={profileRef}>
                                        <button
                                            onClick={() => setIsProfileOpen(!isProfileOpen)}
                                            className="flex items-center gap-2 text-sm font-bold text-[var(--text-primary)] hover:text-[var(--accent-primary)] focus:outline-none"
                                        >
                                            <div className="h-9 w-9 rounded-full bg-gradient-to-br from-blue-600 to-indigo-600 flex items-center justify-center text-white font-black shadow-md shadow-blue-500/20">
                                                {(user?.username || user?.email)?.charAt(0).toUpperCase()}
                                            </div>
                                            <span className="hidden sm:block font-semibold">{user?.username || user?.email?.split('@')[0]}</span>
                                            <svg className={`h-4 w-4 text-gray-400 transition-transform ${isProfileOpen ? 'rotate-180' : ''}`} fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                                            </svg>
                                        </button>

                                        {isProfileOpen && (
                                            <div className="absolute right-0 mt-3 w-56 bg-white border border-gray-100 rounded-2xl shadow-xl py-2 ring-1 ring-black ring-opacity-5 z-50 animate-in fade-in zoom-in-95 duration-200">
                                                <div className="px-4 py-3 border-b border-gray-100 bg-gray-50/50">
                                                    <p className="text-sm font-bold text-gray-900">{user?.username}</p>
                                                    <p className="text-xs text-gray-500 truncate font-medium">{user?.email}</p>
                                                </div>
                                                <div className="p-1">
                                                    <Link to="/dashboard" className="flex items-center gap-2 px-3 py-2 text-sm text-gray-700 hover:bg-gray-50 rounded-lg transition-colors">
                                                        <span className="w-5 h-5 flex items-center justify-center text-gray-400">📊</span>
                                                        Dashboard
                                                    </Link>
                                                    <Link to="/settings" className="flex items-center gap-2 px-3 py-2 text-sm text-gray-700 hover:bg-gray-50 rounded-lg transition-colors">
                                                        <span className="w-5 h-5 flex items-center justify-center text-gray-400">⚙️</span>
                                                        Settings
                                                    </Link>
                                                </div>
                                                <div className="p-1 border-t border-gray-100">
                                                    <button
                                                        onClick={() => {
                                                            setIsProfileOpen(false);
                                                            logout();
                                                        }}
                                                        className="flex w-full items-center gap-2 px-3 py-2 text-sm text-red-600 hover:bg-red-50 rounded-lg transition-colors font-medium"
                                                    >
                                                        <span className="w-5 h-5 flex items-center justify-center">🚪</span>
                                                        Sign out
                                                    </button>
                                                </div>
                                            </div>
                                        )}
                                    </div>
                                ) : (
                                    <div className="hidden md:flex items-center gap-3">
                                        <Link to="/login">
                                            <Button variant="secondary" size="sm" className="font-semibold text-gray-600 hover:text-gray-900 border-none bg-transparent hover:bg-gray-50">
                                                Log In
                                            </Button>
                                        </Link>
                                        <Link to="/register">
                                            <Button variant="primary" size="sm" className="rounded-full px-6 bg-black text-white hover:bg-gray-800 shadow-lg shadow-gray-900/10">
                                                Start for Free
                                            </Button>
                                        </Link>
                                    </div>
                                )}
                            </div>

                            {/* Mobile menu button */}
                            <div className="md:hidden flex items-center ml-4">
                                <button
                                    onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
                                    className="text-gray-500 hover:text-gray-700 focus:outline-none p-2 hover:bg-gray-100 rounded-lg transition-colors"
                                >
                                    <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                        {isMobileMenuOpen ? (
                                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                                        ) : (
                                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
                                        )}
                                    </svg>
                                </button>
                            </div>
                        </div>
                    </div>
                </div>

                {/* Mobile Menu */}
                {isMobileMenuOpen && (
                    <div className="md:hidden border-t border-gray-100 bg-white/95 backdrop-blur-lg animate-in slide-in-from-top duration-300 absolute w-full shadow-xl">
                        <div className="px-4 pt-4 pb-6 space-y-2">
                            {navItems.map((item) => (
                                <Link
                                    key={item.path}
                                    to={item.path}
                                    onClick={() => setIsMobileMenuOpen(false)}
                                    className={`block px-4 py-3 rounded-xl text-base font-semibold transition-all ${location.pathname === item.path
                                        ? 'bg-gray-100 text-gray-900'
                                        : 'text-gray-500 hover:bg-gray-50'
                                        }`}
                                >
                                    {item.label}
                                </Link>
                            ))}
                            {isAuthenticated ? (
                                <Link
                                    to="/dashboard"
                                    onClick={() => setIsMobileMenuOpen(false)}
                                    className="block px-4 py-3 rounded-xl text-base font-semibold text-blue-600 bg-blue-50/50 mt-4"
                                >
                                    Go to Dashboard
                                </Link>
                            ) : (
                                <div className="grid grid-cols-2 gap-3 mt-4">
                                    <Link
                                        to="/login"
                                        onClick={() => setIsMobileMenuOpen(false)}
                                        className="flex items-center justify-center px-4 py-3 rounded-xl text-base font-semibold text-gray-700 bg-gray-50 border border-gray-200 hover:bg-gray-100 transition-colors"
                                    >
                                        Log In
                                    </Link>
                                    <Link
                                        to="/register"
                                        onClick={() => setIsMobileMenuOpen(false)}
                                        className="flex items-center justify-center px-4 py-3 rounded-xl text-base font-semibold text-white bg-black hover:bg-gray-800 shadow-lg shadow-gray-900/10 transition-colors"
                                    >
                                        Start for Free
                                    </Link>
                                </div>
                            )}
                        </div>
                    </div>
                )}
            </header>

            {/* Main Content */}
            <main className="flex-grow">
                {children}
            </main>

            {/* Detailed Footer */}
            <footer className="bg-[var(--bg-primary)] border-t border-[var(--border-color)] mt-auto pt-16 pb-12 transition-colors duration-300">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-5 gap-8 mb-12">
                        <div className="col-span-2 lg:col-span-2 pr-8">
                            <div className="flex items-center gap-2 mb-6">
                                <img src={logo} alt="Vid2Doc" className="h-8 w-auto" />
                                <span className="text-2xl font-black text-[var(--text-primary)] tracking-tight">Vid2Doc</span>
                            </div>
                            <p className="text-[var(--text-secondary)] text-sm leading-relaxed mb-6 max-w-sm">
                                Transform your video content into professional, step-by-step documentation in seconds.
                                Perfect for creators, educators, and technical writers.
                            </p>
                            <div className="flex gap-4">
                                {/* Social Icons - Placeholders */}
                                {['twitter', 'github', 'linkedin', 'discord'].map(social => (
                                    <a key={social} href="#" className="w-10 h-10 rounded-full bg-[var(--bg-secondary)] border border-[var(--border-color)] flex items-center justify-center text-[var(--text-secondary)] hover:text-blue-600 dark:hover:text-blue-400 hover:border-blue-200 dark:hover:border-blue-900 hover:shadow-md transition-all">
                                        <span className="sr-only">{social}</span>
                                        <div className="w-4 h-4 bg-current rounded-sm opacity-50"></div>
                                    </a>
                                ))}
                            </div>
                        </div>

                        <div>
                            <h3 className="font-bold text-[var(--text-primary)] mb-6">Product</h3>
                            <ul className="space-y-4">
                                <li>
                                    <button onClick={() => document.getElementById('features')?.scrollIntoView({ behavior: 'smooth' })} className="text-[var(--text-secondary)] hover:text-blue-600 dark:hover:text-blue-400 transition-colors text-sm font-medium text-left">
                                        Features
                                    </button>
                                </li>
                                <li><Link to="/pricing" className="text-[var(--text-secondary)] hover:text-blue-600 dark:hover:text-blue-400 transition-colors text-sm font-medium">Pricing</Link></li>
                                <li>
                                    <button onClick={() => document.getElementById('how-it-works')?.scrollIntoView({ behavior: 'smooth' })} className="text-[var(--text-secondary)] hover:text-blue-600 dark:hover:text-blue-400 transition-colors text-sm font-medium text-left">
                                        How it Works
                                    </button>
                                </li>
                                <li><Link to="/contact" className="text-[var(--text-secondary)] hover:text-blue-600 dark:hover:text-blue-400 transition-colors text-sm font-medium">Support</Link></li>
                            </ul>
                        </div>

                        <div>
                            <h3 className="font-bold text-[var(--text-primary)] mb-6">Company</h3>
                            <ul className="space-y-4">
                                <li><Link to="/" className="text-[var(--text-secondary)] hover:text-blue-600 dark:hover:text-blue-400 transition-colors text-sm font-medium">About Us</Link></li>
                                <li><Link to="/contact" className="text-[var(--text-secondary)] hover:text-blue-600 dark:hover:text-blue-400 transition-colors text-sm font-medium">Contact</Link></li>
                                <li><Link to="/pricing" className="text-[var(--text-secondary)] hover:text-blue-600 dark:hover:text-blue-400 transition-colors text-sm font-medium">Plans</Link></li>
                                <li><Link to="/" className="text-[var(--text-secondary)] hover:text-blue-600 dark:hover:text-blue-400 transition-colors text-sm font-medium">Privacy</Link></li>
                            </ul>
                        </div>
                    </div>

                    <div className="pt-8 border-t border-[var(--border-color)] flex flex-col md:flex-row justify-between items-center gap-4">
                        <p className="text-[var(--text-secondary)] text-sm font-medium">
                            © {new Date().getFullYear()} Vid2Doc Inc. All rights reserved.
                        </p>
                        <div className="flex gap-8">
                            <Link to="/privacy" className="text-[var(--text-secondary)] hover:text-[var(--text-primary)] text-sm font-medium transition-colors">Privacy Policy</Link>
                            <Link to="/terms" className="text-[var(--text-secondary)] hover:text-[var(--text-primary)] text-sm font-medium transition-colors">Terms of Service</Link>
                        </div>
                    </div>
                </div>
            </footer>
        </div>
    );
};

export default Layout;
