import { useState, useEffect, type FormEvent } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { User, Check, AlertCircle, Loader2 } from 'lucide-react';
import { notification } from '../services/notification';
import Button from '../components/Button';
import Input from '../components/Input';
import api from '../utils/api';

const SetUsername = () => {
    const navigate = useNavigate();
    const location = useLocation();
    const [username, setUsername] = useState('');
    const [loading, setLoading] = useState(false);
    const [checking, setChecking] = useState(false);
    const [availability, setAvailability] = useState<{ available: boolean; message: string } | null>(null);
    const [error, setError] = useState('');

    // Get token from location state or localStorage
    const token = (location.state as { token?: string })?.token || localStorage.getItem('auth_token');

    useEffect(() => {
        if (!token) {
            notification.error('Please login or verify your email to continue.');
            navigate('/login');
        }
    }, [token, navigate]);

    // Real-time availability check (debounced)
    useEffect(() => {
        if (username.length < 3) {
            setAvailability(null);
            return;
        }

        const timer = setTimeout(async () => {
            setChecking(true);
            try {
                const response = await api.get(`/auth/check-username?username=${username}`);
                setAvailability(response.data);
            } catch (err) {
                console.error('Check username error:', err);
            } finally {
                setChecking(false);
            }
        }, 500);

        return () => clearTimeout(timer);
    }, [username]);

    const validateUsername = (value: string) => {
        if (!value) return 'Username is required';
        if (value.length < 3) return 'Username must be at least 3 characters';
        if (value.length > 100) return 'Username must be less than 100 characters';
        if (!/^[a-zA-Z0-9_-]+$/.test(value)) return 'Username can only contain letters, numbers, underscores, and hyphens';
        return '';
    };

    const handleSubmit = async (e: FormEvent) => {
        e.preventDefault();
        const validationError = validateUsername(username);
        if (validationError) {
            setError(validationError);
            return;
        }

        if (availability && !availability.available) {
            setError(availability.message);
            return;
        }

        setLoading(true);
        setError('');

        try {
            // Include the token in the request headers
            const response = await api.post(
                '/auth/set-username',
                { username },
                {
                    headers: {
                        Authorization: `Bearer ${token}`
                    }
                }
            );

            notification.success('Username set successfully!');

            // Store the new token
            if (response.data.access_token) {
                localStorage.setItem('auth_token', response.data.access_token);
            }

            // Navigate to onboarding with new token if provided
            navigate('/onboarding', { state: { token: response.data.access_token } });
        } catch (err: unknown) {
            const errorMessage = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
                || (err as { message?: string })?.message
                || 'An error occurred';
            setError(errorMessage);
            notification.error(errorMessage);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen flex w-full font-sans bg-[var(--bg-primary)] items-center justify-center p-4 transition-colors duration-300">
            <div className="bg-[var(--bg-secondary)] rounded-[1.5rem] shadow-xl shadow-[var(--shadow-color)] p-8 sm:p-12 w-full max-w-lg border border-[var(--border-color)] transition-all duration-300">
                <div className="text-center mb-10">
                    <div className="inline-flex items-center justify-center w-16 h-16 bg-blue-50 dark:bg-blue-900/30 rounded-full mb-6">
                        <User className="w-8 h-8 text-blue-600 dark:text-blue-400" />
                    </div>
                    <h2 className="text-3xl font-extrabold text-[var(--text-primary)] mb-2 tracking-tight">Pick an Identity</h2>
                    <p className="text-[var(--text-secondary)] font-medium">Choose a unique username for your account.</p>
                </div>

                <form onSubmit={handleSubmit} className="space-y-8">
                    <div className="relative">
                        <Input
                            label="Username"
                            value={username}
                            onChange={(value) => {
                                setUsername(value.toLowerCase()); // Lowercase for consistency
                                setError('');
                            }}
                            error={error}
                            placeholder="username123"
                            required
                            className="bg-[var(--bg-primary)] border-[var(--border-color)] focus:border-blue-600 focus:ring-4 focus:ring-blue-600/5 rounded-xl h-14 text-[var(--text-primary)] placeholder-gray-400"
                            icon={User}
                        />

                        {/* Status indicators */}
                        <div className="absolute right-4 top-[48px]">
                            {checking ? (
                                <Loader2 className="w-5 h-5 text-blue-600 animate-spin" />
                            ) : availability && username.length >= 3 ? (
                                availability.available ? (
                                    <Check className="w-5 h-5 text-green-500" />
                                ) : (
                                    <AlertCircle className="w-5 h-5 text-red-500" />
                                )
                            ) : null}
                        </div>

                        {availability && !availability.available && username.length >= 3 && (
                            <p className="mt-2 text-xs font-bold text-red-500 flex items-center gap-1">
                                <AlertCircle className="w-3 h-3" />
                                {availability.message}
                            </p>
                        )}
                        {availability && availability.available && username.length >= 3 && (
                            <p className="mt-2 text-xs font-bold text-green-600 dark:text-green-400 flex items-center gap-1">
                                <Check className="w-3 h-3" />
                                Awesome! This username is available.
                            </p>
                        )}
                    </div>

                    <div className="bg-gray-50/50 dark:bg-gray-900/50 p-5 rounded-xl border border-[var(--border-color)]">
                        <p className="text-[10px] font-black uppercase tracking-widest text-[var(--text-secondary)] mb-3 ml-1">Username Strategy</p>
                        <ul className="space-y-2 text-xs text-[var(--text-secondary)] font-medium">
                            <li className="flex items-center gap-2">
                                <div className="w-1.5 h-1.5 rounded-full bg-blue-600" />
                                3-100 characters long
                            </li>
                            <li className="flex items-center gap-2">
                                <div className="w-1.5 h-1.5 rounded-full bg-blue-600" />
                                Letters, numbers, and hyphens
                            </li>
                        </ul>
                    </div>

                    <Button
                        type="submit"
                        variant="primary"
                        className="w-full h-14 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-xl shadow-lg shadow-blue-500/20 transition-all duration-200 text-base"
                        loading={loading}
                        disabled={!username || !!error || (availability !== null && !availability.available)}
                    >
                        Continue
                    </Button>
                </form>
            </div>
        </div>
    );
};

export default SetUsername;
