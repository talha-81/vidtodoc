import { useState, type FormEvent } from 'react';
import { Link, useSearchParams, useNavigate } from 'react-router-dom';
import { Eye, EyeOff } from 'lucide-react';
import { authService } from '../services/auth';
import { notification } from '../services/notification';
import Button from '../components/Button';
import Input from '../components/Input';

const ResetPassword = () => {
    const [searchParams] = useSearchParams();
    const navigate = useNavigate();
    const token = searchParams.get('token');

    const [password, setPassword] = useState('');
    const [confirmPassword, setConfirmPassword] = useState('');
    const [showPassword, setShowPassword] = useState(false);
    const [loading, setLoading] = useState(false);

    if (!token) {
        return (
            <div className="min-h-screen flex items-center justify-center bg-gray-50 font-sans">
                <div className="text-center p-8 bg-white rounded-2xl shadow-xl max-w-md w-full">
                    <h2 className="text-2xl font-bold text-erpai-navy">Invalid Link</h2>
                    <p className="text-erpai-muted mt-2">This password reset link is invalid or missing a token.</p>
                    <Link to="/login" className="block mt-6 text-erpai-blue hover:underline font-semibold">
                        Return to Login
                    </Link>
                </div>
            </div>
        );
    }

    const handleSubmit = async (e: FormEvent) => {
        e.preventDefault();

        if (password !== confirmPassword) {
            notification.error('Passwords do not match');
            return;
        }

        if (password.length < 8) {
            notification.error('Password must be at least 8 characters');
            return;
        }

        setLoading(true);
        try {
            await authService.resetPassword(token, password);
            notification.success('Password reset successfully! Please login.');
            navigate('/login');
        } catch {
            notification.error('Failed to reset password. Link may be expired.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen flex w-full font-sans">
            {/* Left Side - Hero Section */}
            <div className="hidden lg:flex w-1/2 relative bg-erpai-navy items-center justify-center overflow-hidden">
                <div className="absolute inset-0 bg-blue-900/40 mix-blend-multiply z-10" />
                <div className="absolute inset-0 bg-[url('https://images.unsplash.com/photo-1550751827-4bd374c3f58b?ixlib=rb-1.2.1&auto=format&fit=crop&w=1950&q=80')] bg-cover bg-center opacity-40 grayscale" />

                <div className="relative z-20 max-w-lg px-12 text-white">
                    <h1 className="text-4xl font-bold mb-6 leading-tight">
                        Secure <br />
                        <span className="text-blue-400">Access</span>
                    </h1>
                    <p className="text-lg text-blue-100 leading-relaxed">
                        Set a new password to restore secure access to your Vid2Doc account.
                    </p>
                </div>
            </div>

            {/* Right Side - Form */}
            <div className="w-full lg:w-1/2 flex items-center justify-center bg-[var(--bg-primary)] p-8 sm:p-12 transition-colors duration-300">
                <div className="w-full max-w-[440px] space-y-8">
                    <div className="text-center space-y-2">
                        <div className="inline-flex items-center gap-2 mb-4">
                            <span className="text-3xl font-bold tracking-tighter text-[var(--text-primary)]">
                                Vid2Doc
                            </span>
                        </div>
                        <h2 className="text-2xl font-bold text-[var(--text-primary)]">Reset Password</h2>
                        <p className="text-[var(--text-secondary)]">Create a new secure password</p>
                    </div>

                    <form className="space-y-5" onSubmit={handleSubmit}>
                        <Input
                            label=""
                            type={showPassword ? "text" : "password"}
                            rightElement={
                                <button
                                    type="button"
                                    onClick={() => setShowPassword(!showPassword)}
                                    className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-300 focus:outline-none p-2"
                                >
                                    {showPassword ? <EyeOff size={20} /> : <Eye size={20} />}
                                </button>
                            }
                            value={password}
                            onChange={(value) => setPassword(value)}
                            placeholder="New Password"
                            required
                            className="bg-[var(--bg-secondary)] border-[var(--border-color)] focus:border-[var(--accent-primary)] focus:ring-[var(--accent-primary)]/20 rounded-xl h-14 text-[var(--text-primary)]"
                        />

                        <Input
                            label=""
                            type={showPassword ? "text" : "password"}
                            value={confirmPassword}
                            onChange={(value) => setConfirmPassword(value)}
                            placeholder="Confirm New Password"
                            required
                            className="bg-[var(--bg-secondary)] border-[var(--border-color)] focus:border-[var(--accent-primary)] focus:ring-[var(--accent-primary)]/20 rounded-xl h-14 text-[var(--text-primary)]"
                        />

                        <Button
                            type="submit"
                            variant="primary"
                            className="w-full h-14 bg-[var(--accent-primary)] hover:bg-[var(--accent-hover)] text-white font-bold rounded-xl shadow-lg shadow-blue-900/20 transition-all text-lg"
                            loading={loading}
                        >
                            Reset Password
                        </Button>
                    </form>
                </div>
            </div>
        </div>
    );
};

export default ResetPassword;
