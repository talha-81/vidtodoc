import { useEffect, useState, useRef } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { notification } from '../services/notification';
import { APP_CONFIG } from '../constants/api';
import Button from '../components/Button';

const VerifyEmail = () => {
    const [searchParams] = useSearchParams();
    const navigate = useNavigate();
    const [status, setStatus] = useState<'verifying' | 'success' | 'error'>(() => {
        return searchParams.get('token') ? 'verifying' : 'error';
    });

    const verificationRef = useRef(false);

    useEffect(() => {
        const token = searchParams.get('token');

        // If no token, return (initial state handles the error view)
        if (!token) return;

        // Prevent double execution (Strict Mode runs effects twice)
        if (verificationRef.current) return;
        verificationRef.current = true;

        // IMPORTANT: Clear old session tokens to prevent "account mixing"
        console.log('[VerifyEmail] Clearing old session tokens for fresh verification...');
        localStorage.removeItem(APP_CONFIG.TOKEN_KEY);
        localStorage.removeItem(APP_CONFIG.REFRESH_TOKEN_KEY);
        sessionStorage.removeItem('onboarding_temp_token');

        const verify = async () => {
            try {
                const response = await fetch(`http://localhost:8000/api/auth/verify-email`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ token }),
                });

                if (!response.ok) {
                    throw new Error('Verification failed');
                }

                const data = await response.json();
                setStatus('success');
                notification.success('Email verified successfully!');

                // Redirect based on onboarding status
                if (data.needs_username) {
                    // User needs to set username first
                    setTimeout(() => navigate('/set-username', { state: { token: data.access_token } }), 2000);
                } else if (data.needs_onboarding) {
                    // Username is set, but onboarding not complete
                    setTimeout(() => navigate('/onboarding', { state: { token: data.access_token } }), 2000);
                } else {
                    // Everything is complete, redirect to login
                    setTimeout(() => navigate('/login'), 2000);
                }
            } catch (error: unknown) {
                console.error('Verification error:', error);
                setStatus('error');
                notification.error('Verification failed. Token may be expired.');
            }
        };

        verify();
    }, [searchParams, navigate]);

    return (
        <div className="min-h-screen flex w-full font-sans bg-[var(--bg-primary)] items-center justify-center p-4 transition-colors duration-300">
            <div className="bg-[var(--bg-secondary)] rounded-[1.5rem] shadow-xl shadow-[var(--shadow-color)] p-8 sm:p-12 w-full max-w-lg text-center border border-[var(--border-color)] transition-all duration-300">

                {status === 'verifying' && (
                    <div className="space-y-6">
                        <div className="w-16 h-16 mx-auto border-4 border-blue-600 border-t-transparent rounded-full animate-spin"></div>
                        <h2 className="text-2xl font-extrabold text-[var(--text-primary)] tracking-tight">Verifying your email...</h2>
                        <p className="text-[var(--text-secondary)] font-medium">Please wait while we confirm your email address.</p>
                    </div>
                )}

                {status === 'success' && (
                    <div className="space-y-6 animate-in fade-in zoom-in-95 duration-300">
                        <div className="w-20 h-20 bg-green-50 dark:bg-green-900/30 rounded-full flex items-center justify-center mx-auto mb-2">
                            <svg className="w-10 h-10 text-green-600 dark:text-green-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                            </svg>
                        </div>
                        <div className="space-y-2">
                            <h2 className="text-2xl font-extrabold text-[var(--text-primary)] tracking-tight">Email Verified!</h2>
                            <p className="text-[var(--text-secondary)] font-medium">Thank you for verifying your email. You're almost there!</p>
                        </div>
                        <div className="flex flex-col items-center gap-4">
                            <p className="text-xs font-bold uppercase tracking-widest text-blue-600 animate-pulse">Redirecting you now...</p>
                            <Button
                                variant="primary"
                                onClick={() => navigate('/login')}
                                className="w-full h-12 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-xl shadow-lg shadow-blue-500/20"
                            >
                                Continue to Login
                            </Button>
                        </div>
                    </div>
                )}

                {status === 'error' && (
                    <div className="space-y-6 animate-in fade-in zoom-in-95 duration-300">
                        <div className="w-20 h-20 bg-red-50 dark:bg-red-900/30 rounded-full flex items-center justify-center mx-auto mb-2">
                            <svg className="w-10 h-10 text-red-600 dark:text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                            </svg>
                        </div>
                        <div className="space-y-2">
                            <h2 className="text-2xl font-extrabold text-[var(--text-primary)] tracking-tight">Verification Failed</h2>
                            <p className="text-[var(--text-secondary)] font-medium">The verification link is invalid or has expired.</p>
                        </div>
                        <Button
                            variant="outline"
                            onClick={() => navigate('/login')}
                            className="w-full h-12 border-2 border-[var(--border-color)] text-[var(--text-secondary)] hover:border-blue-100 dark:hover:border-blue-900 hover:text-blue-600 dark:hover:text-blue-400 font-bold rounded-xl transition-all"
                        >
                            Back to Login
                        </Button>
                    </div>
                )}
            </div>
        </div>
    );
};

export default VerifyEmail;
