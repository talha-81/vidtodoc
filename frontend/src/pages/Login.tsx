import { useState, useEffect, type FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Eye, EyeOff, Mail, Lock, Check } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import { notification } from '../services/notification';
import Button from '../components/Button';
import Input from '../components/Input';
// import Dashboard from '../pages/Dashboard';

const Login = () => {
    const navigate = useNavigate();

    const { login, error, clearError, isAuthenticated, user, loading: authLoading } = useAuth();

    const [formData, setFormData] = useState({
        username: '',
        password: '',
        rememberMe: false,
    });
    const [showPassword, setShowPassword] = useState(false);
    const [loading, setLoading] = useState(false);
    const [formErrors, setFormErrors] = useState<{
        username?: string;
        password?: string;
    }>({});

    // Clear errors on mount
    useEffect(() => {
        clearError();
    }, [clearError]);

    // Handle redirects after authentication
    useEffect(() => {
        // Only redirect if we're authenticated and not currently loading
        if (isAuthenticated && user && !authLoading) {
            // Determine redirect path
            let redirectPath = '/dashboard';

            if (!user.username) {
                redirectPath = '/set-username';
            } else if (!user.onboarding_completed) {
                redirectPath = '/onboarding';
            }

            // Navigate with replace to prevent back button issues
            navigate(redirectPath, { replace: true });
        }
    }, [isAuthenticated, user, authLoading, navigate]);

    // Show loading spinner while checking authentication
    if (authLoading) {
        return (
            <div className="min-h-screen flex items-center justify-center bg-gray-50">
                <div className="flex flex-col items-center gap-4">
                    <div className="w-12 h-12 border-4 border-blue-600 border-t-transparent rounded-full animate-spin" />
                    <p className="text-gray-500 font-bold uppercase tracking-widest text-[10px]">Checking session...</p>
                </div>
            </div>
        );
    }

    // If already authenticated, don't show login form
    if (isAuthenticated && user) {
        return (
            <div className="flex items-center justify-center min-h-[60vh]">
                <div className="text-center">
                    <h2 className="text-2xl font-bold text-gray-900">Loading...</h2>
                    <p className="text-gray-500">Please wait while we access your account.</p>
                </div>
            </div>
        );
    }

    const validate = () => {
        const errors: typeof formErrors = {};
        if (!formData.username) errors.username = 'Email/Username is required';
        if (!formData.password) errors.password = 'Password is required';
        setFormErrors(errors);
        return Object.keys(errors).length === 0;
    };

    const handleSubmit = async (e: FormEvent) => {
        e.preventDefault();
        clearError();
        setFormErrors({});

        if (!validate()) return;

        setLoading(true);
        try {
            await login({
                username: formData.username,
                password: formData.password,
                remember_me: formData.rememberMe,
            });
            // Success notification
            notification.success('Welcome back!');
            // Navigation will be handled by the useEffect
        } catch (err: unknown) {
            // Error handling with redirects
            const errorMessage = (err as Error).message || '';

            if (errorMessage === 'User not registered') {
                notification.error('User not registered. Redirecting to registration...');
                setTimeout(() => navigate('/register'), 1500);
            } else if (errorMessage === 'Account unverified') {
                // Fixed: used notification.warn instead of notification.warning
                notification.warn('Account unverified. Redirecting to verification...');
                setTimeout(() => {
                    navigate(`/register?mode=verification&email=${encodeURIComponent(formData.username)}`);
                }, 1500);
            } else {
                console.error('Login failed:', err);
                // Standard error display is handled by context/UI
            }
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen flex w-full font-sans bg-[var(--bg-primary)] transition-colors duration-300">
            {/* Left Side - Hero Section */}
            <div className="hidden lg:flex w-1/2 relative bg-blue-900 items-center justify-center overflow-hidden">
                <div className="absolute inset-0 bg-blue-900/40 mix-blend-multiply z-10" />
                <div className="absolute inset-0 bg-[url('https://images.unsplash.com/photo-1497215728101-856f4ea42174?ixlib=rb-1.2.1&auto=format&fit=crop&w=1950&q=80')] bg-cover bg-center opacity-50 grayscale" />

                <div className="relative z-20 max-w-lg px-12 text-white">
                    <h1 className="text-5xl font-bold mb-6 leading-tight">
                        Welcome to <br />
                        <span className="text-blue-400">Vid2Doc</span>
                    </h1>
                    <p className="text-lg text-blue-100 leading-relaxed">
                        Sign in to access your generated tutorials and manage your video conversion projects.
                    </p>
                </div>
            </div>

            {/* Right Side - Login Form */}
            <div className="w-full lg:w-1/2 flex items-center justify-center bg-[var(--bg-primary)] p-8 sm:p-12 transition-colors duration-300">
                <div className="w-full max-w-[440px] space-y-8">
                    <div className="text-center space-y-2">
                        <div className="inline-flex items-center gap-2 mb-4">
                            <span className="text-4xl font-bold tracking-tighter text-[var(--accent-primary)]">
                                Vid2Doc
                            </span>
                        </div>
                        <h2 className="text-xl text-[var(--text-secondary)] font-medium">Access your Dashboard</h2>
                    </div>

                    <form className="space-y-6" onSubmit={handleSubmit}>
                        {/* Error Display */}
                        {error && (
                            <div className="space-y-3">
                                <div className="p-4 rounded-xl bg-red-50 dark:bg-red-900/20 border border-red-100 dark:border-red-900/50 text-red-600 dark:text-red-400 text-sm font-medium">
                                    {error}
                                </div>
                            </div>
                        )}

                        {/* Form Fields */}
                        <div className="space-y-5">
                            <Input
                                label=""
                                value={formData.username}
                                onChange={(value) => setFormData({ ...formData, username: value })}
                                error={formErrors.username}
                                placeholder="Email address"
                                required
                                icon={Mail}
                            />

                            <Input
                                label=""
                                type={showPassword ? "text" : "password"}
                                value={formData.password}
                                onChange={(value) => setFormData({ ...formData, password: value })}
                                error={formErrors.password}
                                placeholder="Password"
                                required
                                icon={Lock}
                                rightElement={
                                    <button
                                        type="button"
                                        onClick={() => setShowPassword(!showPassword)}
                                        className="text-[var(--text-secondary)] hover:text-[var(--text-primary)] focus:outline-none transition-colors p-2"
                                    >
                                        {showPassword ? <EyeOff size={20} /> : <Eye size={20} />}
                                    </button>
                                }
                            />
                        </div>

                        {/* Remember Me & Forgot Password */}
                        <div className="flex items-center justify-between">
                            <label className="flex items-center gap-2 cursor-pointer group">
                                <div className="relative">
                                    <input
                                        type="checkbox"
                                        checked={formData.rememberMe}
                                        onChange={(e) => setFormData({ ...formData, rememberMe: e.target.checked })}
                                        className="peer sr-only"
                                    />
                                    <div className="w-5 h-5 border-2 border-[var(--border-color)] rounded-md bg-[var(--bg-secondary)] peer-checked:bg-blue-600 peer-checked:border-blue-600 transition-all duration-200" />
                                    <div className="absolute inset-0 flex items-center justify-center text-white opacity-0 peer-checked:opacity-100 transition-opacity">
                                        <Check size={14} strokeWidth={4} />
                                    </div>
                                </div>

                                <span className="text-sm font-semibold text-gray-500 dark:text-gray-400 group-hover:text-gray-700 dark:group-hover:text-gray-300 transition-colors">Remember me</span>
                            </label>

                            <Link
                                to="/forgot-password"
                                className="text-sm font-semibold text-gray-400 dark:text-gray-500 hover:text-blue-600 dark:hover:text-blue-400 hover:underline decoration-2 underline-offset-4 transition-all"
                            >
                                Forgot password?
                            </Link>
                        </div>

                        {/* Submit Button */}
                        <Button
                            type="submit"
                            variant="primary"
                            className="w-full h-14 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-xl shadow-lg shadow-blue-500/20 transition-all duration-200 text-lg"
                            loading={loading}
                        >
                            Login
                        </Button>
                    </form>

                    {/* Footer */}
                    <div className="pt-8 border-t border-gray-100 dark:border-gray-800 text-center">
                        <p className="text-xs text-gray-400 dark:text-gray-500 max-w-xs mx-auto">
                            Secure enterprise access powered by advanced authentication
                        </p>
                        <p className="mt-4 text-sm text-[var(--text-secondary)]">
                            Don't have an account?{' '}
                            <Link to="/register" className="font-bold text-blue-600 hover:text-blue-700 dark:text-blue-400 dark:hover:text-blue-300">
                                Register here
                            </Link>
                        </p>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Login;
