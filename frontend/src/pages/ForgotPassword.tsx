import { useState, type FormEvent } from 'react';
import { Link } from 'react-router-dom';
import { authService } from '../services/auth';
import { notification } from '../services/notification';
import Button from '../components/Button';
import Input from '../components/Input';

const ForgotPassword = () => {
    const [email, setEmail] = useState('');
    const [loading, setLoading] = useState(false);
    const [submitted, setSubmitted] = useState(false);

    const handleSubmit = async (e: FormEvent) => {
        e.preventDefault();
        setLoading(true);

        try {
            await authService.forgotPassword(email);
            setSubmitted(true);
            notification.success('Reset instructions sent to your email.');
        } catch {
            notification.error('Failed to send reset email. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen flex w-full font-sans">
            {/* Left Side - Hero Section */}
            <div className="hidden lg:flex w-1/2 relative bg-erpai-navy items-center justify-center overflow-hidden">
                <div className="absolute inset-0 bg-blue-900/40 mix-blend-multiply z-10" />
                <div className="absolute inset-0 bg-[url('https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?ixlib=rb-1.2.1&auto=format&fit=crop&w=1950&q=80')] bg-cover bg-center opacity-40 grayscale" />

                <div className="relative z-20 max-w-lg px-12 text-white">
                    <h1 className="text-4xl font-bold mb-6 leading-tight">
                        Account <br />
                        <span className="text-blue-400">Recovery</span>
                    </h1>
                    <p className="text-lg text-blue-100 leading-relaxed">
                        Securely restore access to your Vid2Doc account.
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
                    </div>

                    {!submitted ? (
                        <>
                            <div className="text-center">
                                <h2 className="text-2xl font-bold text-[var(--text-primary)]">Forgot Password?</h2>
                                <p className="text-[var(--text-secondary)] mt-2">Enter your email to receive reset instructions</p>
                            </div>

                            <form className="space-y-6" onSubmit={handleSubmit}>
                                <Input
                                    label=""
                                    type="email"
                                    value={email}
                                    onChange={(value) => setEmail(value)}
                                    placeholder="Enter your email address"
                                    required
                                    className="bg-[var(--bg-secondary)] border-[var(--border-color)] focus:border-[var(--accent-primary)] focus:ring-[var(--accent-primary)]/20 rounded-xl h-14 text-[var(--text-primary)]"
                                />

                                <Button
                                    type="submit"
                                    variant="primary"
                                    className="w-full h-14 bg-[var(--accent-primary)] hover:bg-[var(--accent-hover)] text-white font-bold rounded-xl shadow-lg shadow-blue-900/20 transition-all text-lg"
                                    loading={loading}
                                >
                                    Send Reset Link
                                </Button>

                                <div className="text-center">
                                    <Link to="/login" className="text-sm font-semibold text-[var(--text-secondary)] hover:text-[var(--text-primary)] transition-colors">
                                        ← Back to Sign In
                                    </Link>
                                </div>
                            </form>
                        </>
                    ) : (
                        <div className="text-center space-y-6 animate-in fade-in zoom-in-95 duration-300">
                            <div className="w-20 h-20 bg-blue-50 dark:bg-blue-900/30 rounded-full flex items-center justify-center mx-auto">
                                <svg className="w-10 h-10 text-[var(--accent-primary)]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                                </svg>
                            </div>
                            <div className="space-y-2">
                                <h3 className="text-xl font-bold text-[var(--text-primary)]">Check your email</h3>
                                <p className="text-[var(--text-secondary)]">
                                    We've sent password reset instructions to <strong className="text-[var(--text-primary)]">{email}</strong>
                                </p>
                            </div>
                            <Link to="/login">
                                <Button variant="outline" className="w-full h-14 rounded-xl font-semibold border-2 border-[var(--border-color)] text-[var(--text-secondary)] hover:border-[var(--accent-primary)] hover:text-[var(--accent-primary)]">
                                    Return to Sign In
                                </Button>
                            </Link>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

export default ForgotPassword;
