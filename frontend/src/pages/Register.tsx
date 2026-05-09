import { useState, useEffect } from 'react';
import type { FormEvent } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { Eye, EyeOff } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import { notification } from '../services/notification';
import Button from '../components/Button';
import Input from '../components/Input';

const Register = () => {
    const navigate = useNavigate();
    const [searchParams] = useSearchParams();
    const { register, loading, error, isAuthenticated, clearError, resendVerification } = useAuth(); // Added resendVerification
    const [showPassword, setShowPassword] = useState(false);
    const [showConfirmPassword, setShowConfirmPassword] = useState(false);
    const [success, setSuccess] = useState(false);
    const [resendLoading, setResendLoading] = useState(false);
    const [resendSuccess, setResendSuccess] = useState(false);
    const [timer, setTimer] = useState(0);

    // Get params
    const urlTier = searchParams.get('tier') as 'free' | 'pro' || 'free';
    const mode = searchParams.get('mode');
    const emailParam = searchParams.get('email');

    useEffect(() => {
        if (isAuthenticated) {
            navigate('/dashboard');
        }
    }, [isAuthenticated, navigate]);

    useEffect(() => {
        // If in verification mode, show success screen immediately
        if (mode === 'verification' && emailParam) {
            setSuccess(true);
        }
    }, [mode, emailParam]);

    useEffect(() => {
        if (error) notification.error(error);
    }, [error]);

    useEffect(() => {
        let interval: NodeJS.Timeout;
        if (timer > 0) {
            interval = setInterval(() => {
                setTimer((prev) => prev - 1);
            }, 1000);
        }
        return () => clearInterval(interval);
    }, [timer]);

    const [formData, setFormData] = useState({
        email: emailParam || '',
        password: '',
        confirmPassword: '',
        tier: urlTier,
    });

    const [termsAccepted, setTermsAccepted] = useState(false);

    const [formErrors, setFormErrors] = useState<{
        email?: string;
        password?: string;
        confirmPassword?: string;
        terms?: string;
    }>({});

    const calculatePasswordStrength = (password: string) => {
        let strength = 0;
        if (password.length >= 8) strength++;
        if (/[A-Z]/.test(password)) strength++;
        if (/[0-9]/.test(password)) strength++;
        if (/[^A-Za-z0-9]/.test(password)) strength++;
        return strength;
    };

    const getStrengthColor = (strength: number) => {
        if (strength === 0) return 'bg-gray-200';
        if (strength <= 1) return 'bg-red-400';
        if (strength === 2) return 'bg-yellow-400';
        if (strength === 3) return 'bg-blue-400';
        return 'bg-green-500';
    };

    const validate = () => {
        const errors: typeof formErrors = {};
        if (!formData.email) errors.email = 'Email is required';
        else if (!/\S+@\S+\.\S+/.test(formData.email)) errors.email = 'Email is invalid';
        if (!formData.password) errors.password = 'Password is required';
        else if (formData.password.length < 8) errors.password = 'Password must be at least 8 characters';
        else if (!/(?=.*[a-zA-Z])(?=.*[0-9])/.test(formData.password)) errors.password = 'Password must contain at least one letter and one number';
        if (formData.password !== formData.confirmPassword) errors.confirmPassword = 'Passwords do not match';
        if (!termsAccepted) errors.terms = 'You must accept the terms and conditions';

        setFormErrors(errors);
        return Object.keys(errors).length === 0;
    };

    const handleSubmit = async (e: FormEvent) => {
        e.preventDefault();
        clearError();
        if (!validate()) return;

        try {
            await register({
                email: formData.email,
                password: formData.password,
                tier: formData.tier as 'free' | 'pro',
            });
            setSuccess(true);
            notification.success('Account created! Please check your email.');
        } catch {
            // Error handled by context
        }
    };

    const handleResendVerification = async () => {
        if (timer > 0) return;
        setResendLoading(true);
        setResendSuccess(false);
        try {
            await resendVerification(formData.email);

            setResendSuccess(true);
            setTimer(60);
            notification.success('Verification email sent again!');
            setTimeout(() => setResendSuccess(false), 3000);
        } catch (error) {
            console.error('Resend verification failed:', error);
            notification.error('Failed to resend email. Please try again.');
        } finally {
            setResendLoading(false);
        }
    };

    const passwordStrength = calculatePasswordStrength(formData.password);

    if (success) {
        return (
            <div className="min-h-screen flex w-full font-sans bg-[var(--bg-primary)] items-center justify-center p-4 transition-colors duration-300">
                <div className="bg-[var(--bg-secondary)] rounded-2xl shadow-xl p-8 sm:p-12 w-full max-w-lg text-center border border-[var(--border-color)]">
                    <div className="w-20 h-20 bg-green-50 dark:bg-green-900/20 rounded-full flex items-center justify-center mx-auto mb-6">
                        <svg className="w-10 h-10 text-green-600 dark:text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 19v-8.93a2 2 0 01.89-1.664l7-4.666a2 2 0 012.22 0l7 4.666A2 2 0 0121 10.07V19M3 19a2 2 0 002 2h14a2 2 0 002-2M3 19l6.75-4.5M21 19l-6.75-4.5M3 10l6.75 4.5M21 10l-6.75 4.5m0 0l-1.14.76a2 2 0 01-2.22 0l-1.14-.76" />
                        </svg>
                    </div>
                    <h2 className="text-3xl font-bold text-[var(--text-primary)] mb-4">Check your email</h2>
                    <p className="text-[var(--text-secondary)] mb-8 text-lg">
                        We've sent a verification link to <strong className="text-[var(--text-primary)]">{formData.email}</strong>.<br />
                        Please verify your account to continue.
                    </p>
                    <div className="space-y-3">
                        <Link to="/login">
                            <Button variant="primary" className="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold h-14 rounded-xl shadow-lg shadow-blue-500/20">
                                Return to Sign In
                            </Button>
                        </Link>
                        <Button
                            variant="secondary"
                            onClick={handleResendVerification}
                            loading={resendLoading}
                            disabled={resendSuccess || timer > 0}
                            className="w-full h-12 rounded-xl border-2 border-[var(--border-color)] text-[var(--text-primary)] hover:border-blue-600 dark:hover:border-blue-500 hover:bg-blue-50 dark:hover:bg-blue-900/10 transition-all bg-transparent"
                        >
                            {resendSuccess ? '✓ Email Sent!' : timer > 0 ? `Resend in ${timer}s` : 'Resend Verification Email'}
                        </Button>
                    </div>
                </div>
            </div>
        );
    }

    return (
        <div className="min-h-screen flex w-full font-sans bg-[var(--bg-primary)] transition-colors duration-300">
            {/* Left Side - Hero Section */}
            <div className="hidden lg:flex w-1/2 relative bg-blue-900 items-center justify-center overflow-hidden">
                <div className="absolute inset-0 bg-blue-900/40 mix-blend-multiply z-10" />
                <div className="absolute inset-0 bg-[url('https://images.unsplash.com/photo-1551434678-e076c223a692?ixlib=rb-1.2.1&auto=format&fit=crop&w=1950&q=80')] bg-cover bg-center opacity-40 grayscale" />

                <div className="relative z-20 max-w-lg px-12 text-white">
                    <h1 className="text-4xl font-bold mb-6 leading-tight">
                        Join <span className="text-blue-400">Vid2Doc</span>
                    </h1>
                    <p className="text-lg text-blue-100 leading-relaxed">
                        Turn your videos into clear, step-by-step tutorials and documentation instantly.
                        The most advanced AI-powered video-to-document converter.
                    </p>
                </div>
            </div>

            {/* Right Side - Register Form */}
            <div className="w-full lg:w-1/2 flex items-center justify-center bg-[var(--bg-primary)] p-6 sm:p-12 overflow-y-auto transition-colors duration-300">
                <div className="w-full max-w-[480px] space-y-6">
                    <div className="text-center space-y-2">
                        <h2 className="text-3xl font-bold text-[var(--text-primary)] tracking-tight">Create Account</h2>
                        <p className="text-[var(--text-secondary)]">Sign up to get started</p>
                    </div>

                    <form className="space-y-4" onSubmit={handleSubmit}>
                        <div className="grid grid-cols-1 gap-4">
                            <Input
                                label=""
                                type="email"
                                value={formData.email}
                                onChange={(value) => setFormData({ ...formData, email: value })}
                                error={formErrors.email}
                                placeholder="Email address"
                                required
                            />

                            <Input
                                label=""
                                type={showPassword ? "text" : "password"}
                                rightElement={
                                    <button type="button" onClick={() => setShowPassword(!showPassword)} className="text-[var(--text-secondary)] hover:text-[var(--text-primary)] p-2">
                                        {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                                    </button>
                                }
                                value={formData.password}
                                onChange={(value) => setFormData({ ...formData, password: value })}
                                error={formErrors.password}
                                placeholder="Password"
                                required
                            />

                            {formData.password && (
                                <div className="flex gap-1 h-1 px-1">
                                    {[1, 2, 3, 4].map((level) => (
                                        <div key={level} className={`flex-1 rounded-full transition-colors duration-300 ${passwordStrength >= level ? getStrengthColor(passwordStrength) : 'bg-gray-200 dark:bg-gray-700'}`} />
                                    ))}
                                </div>
                            )}

                            <Input
                                label=""
                                type={showConfirmPassword ? "text" : "password"}
                                rightElement={
                                    <button type="button" onClick={() => setShowConfirmPassword(!showConfirmPassword)} className="text-[var(--text-secondary)] hover:text-[var(--text-primary)] p-2">
                                        {showConfirmPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                                    </button>
                                }
                                value={formData.confirmPassword}
                                onChange={(value) => setFormData({ ...formData, confirmPassword: value })}
                                error={formErrors.confirmPassword}
                                placeholder="Confirm Password"
                                required
                            />
                        </div>

                        {/* Plan Selection */}
                        <div className="bg-blue-50/50 dark:bg-blue-900/10 p-4 rounded-xl flex justify-between items-center border border-blue-100/50 dark:border-blue-800/30">
                            <div>
                                <p className="text-xs font-bold text-blue-400 dark:text-blue-300 uppercase tracking-wider">Selected Plan</p>
                                <p className="font-bold text-[var(--text-primary)] text-sm flex items-center gap-2 mt-1">
                                    {formData.tier === 'pro' && <span className="w-2 h-2 rounded-full bg-blue-500"></span>}
                                    {formData.tier.toUpperCase()} Edition
                                </p>
                            </div>
                            <Link to="/pricing" className="text-xs font-bold text-blue-600 hover:text-blue-800 dark:text-blue-300 dark:hover:text-blue-200 bg-[var(--bg-secondary)] px-3 py-1.5 rounded-lg shadow-sm border border-blue-100 dark:border-blue-900/50 transition-colors">
                                Change
                            </Link>
                        </div>

                        {/* Terms and Conditions */}
                        <div className="flex items-start">
                            <div className="flex items-center h-5">
                                <input
                                    id="terms"
                                    name="terms"
                                    type="checkbox"
                                    checked={termsAccepted}
                                    onChange={(e) => {
                                        setTermsAccepted(e.target.checked);
                                        if (e.target.checked && formErrors.terms) {
                                            setFormErrors(prev => ({ ...prev, terms: undefined }));
                                        }
                                    }}
                                    className="h-4 w-4 rounded border-[var(--border-color)] bg-[var(--bg-secondary)] text-blue-600 focus:ring-blue-500 dark:focus:ring-blue-400 transition-all cursor-pointer"
                                />
                            </div>
                            <div className="ml-3 text-sm">
                                <label htmlFor="terms" className="font-medium text-[var(--text-secondary)]">
                                    I agree to the <Link to="/terms" className="text-blue-600 hover:text-blue-500 dark:text-blue-400 dark:hover:text-blue-300 hover:underline">Terms of Service</Link> and <Link to="/privacy" className="text-blue-600 hover:text-blue-500 dark:text-blue-400 dark:hover:text-blue-300 hover:underline">Privacy Policy</Link>
                                </label>
                                {formErrors.terms && (
                                    <p className="text-red-500 dark:text-red-400 text-xs mt-1">{formErrors.terms}</p>
                                )}
                            </div>
                        </div>

                        {error && (
                            <div className="rounded-xl bg-red-50 dark:bg-red-900/20 p-3 text-red-600 dark:text-red-400 text-sm font-medium border border-red-100 dark:border-red-900/50">
                                {error}
                            </div>
                        )}

                        <Button
                            type="submit"
                            variant="primary"
                            className="w-full h-14 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-xl shadow-lg shadow-blue-500/20 transition-all duration-200 mt-4 text-lg"
                            loading={loading}
                        >
                            Register
                        </Button>

                        <p className="text-center text-sm text-[var(--text-secondary)] mt-6">
                            Already have an account?{' '}
                            <Link to="/login" className="font-bold text-blue-600 hover:text-blue-700 dark:text-blue-400 dark:hover:text-blue-300">
                                Sign in
                            </Link>
                        </p>
                    </form>
                </div>
            </div>
        </div>
    );
};

export default Register;
