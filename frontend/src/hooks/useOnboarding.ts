import { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { notification } from '../services/notification';
import { useAuth } from './useAuth';
import { APP_CONFIG } from '../constants/api';
import api from '../utils/api';

export interface OnboardingState {
    primaryUseCase: string;
    videoTypes: string[];
    userRole: string;
}

export const useOnboarding = () => {
    const navigate = useNavigate();
    const location = useLocation();
    const { refetchUser, isAuthenticated, user, loading: authLoading } = useAuth();
    const [loading, setLoading] = useState(false);
    const [currentSlide, setCurrentSlide] = useState(0);
    const [token, setToken] = useState<string>('');
    const [formData, setFormData] = useState<OnboardingState>({
        primaryUseCase: '',
        videoTypes: [],
        userRole: '',
    });

    // Token and Status initialization
    useEffect(() => {
        if (authLoading) {
            console.log('[Onboarding] Auth still loading, waiting...');
            return;
        }

        console.log('[Onboarding] Auth loaded. isAuthenticated:', isAuthenticated, 'user:', user);

        // 1. Check if already onboarded (from context)
        if (isAuthenticated && user?.onboarding_completed) {
            console.log('[Onboarding] User already completed onboarding, redirecting to dashboard');
            navigate('/dashboard', { replace: true });
            return;
        }

        const stateToken = (location.state as { token?: string })?.token;
        const sessionToken = sessionStorage.getItem('onboarding_temp_token');
        const authToken = localStorage.getItem(APP_CONFIG.TOKEN_KEY);

        if (stateToken) {
            console.log('[Onboarding] Using state token');
            setToken(stateToken);
            sessionStorage.setItem('onboarding_temp_token', stateToken);
        } else if (sessionToken) {
            console.log('[Onboarding] Using session token');
            setToken(sessionToken);
        } else if (authToken) {
            console.log('[Onboarding] Using auth token from localStorage');
            // Fallback to existing auth token if user is logged in
            setToken(authToken);
        } else {
            console.log('[Onboarding] No token found, redirecting to login');
            notification.error('Invalid session. Please log in again.');
            navigate('/login');
        }
    }, [location.state, navigate, isAuthenticated, user, authLoading]);

    const handleVideoTypeToggle = (type: string) => {
        setFormData((prev) => ({
            ...prev,
            videoTypes: prev.videoTypes.includes(type)
                ? prev.videoTypes.filter((t) => t !== type)
                : [...prev.videoTypes, type],
        }));
    };

    const updateField = (field: keyof OnboardingState, value: string) => {
        setFormData(prev => ({ ...prev, [field]: value }));
    };

    const canProceed = () => {
        if (currentSlide === 0) return formData.primaryUseCase !== '';
        if (currentSlide === 1) return formData.videoTypes.length > 0;
        if (currentSlide === 2) return formData.userRole !== '';
        return false;
    };

    const nextSlide = () => {
        if (currentSlide < 2) setCurrentSlide(curr => curr + 1);
    };

    const prevSlide = () => {
        if (currentSlide > 0) setCurrentSlide(curr => curr - 1);
    };

    const handleComplete = async () => {
        if (!canProceed()) {
            notification.error('Please complete all fields');
            return;
        }

        if (!token) {
            notification.error('Invalid session. Please log in again.');
            navigate('/login');
            return;
        }

        setLoading(true);

        try {
            const response = await api.post('/auth/complete-onboarding', {
                primary_use_case: formData.primaryUseCase,
                video_types: formData.videoTypes.join(', '),
                user_role: formData.userRole,
            });

            const data = response.data;

            localStorage.setItem(APP_CONFIG.TOKEN_KEY, data.access_token);
            localStorage.setItem(APP_CONFIG.REFRESH_TOKEN_KEY, data.refresh_token);
            sessionStorage.removeItem('onboarding_temp_token');

            notification.success('Welcome to Vid2Doc!');
            await refetchUser();
            navigate('/dashboard');
        } catch (err: unknown) {
            const axiosError = err as { response?: { data?: { detail?: string } } };
            // If onboarding is already completed, treat as success and redirect
            if (axiosError.response?.data?.detail?.includes('already completed')) {
                await refetchUser();
                navigate('/dashboard');
                return;
            }

            const errorMessage = axiosError.response?.data?.detail
                || (err as Error).message
                || 'An error occurred';
            notification.error(errorMessage);
        } finally {
            setLoading(false);
        }
    };

    return {
        currentSlide,
        formData,
        loading,
        canProceed,
        nextSlide,
        prevSlide,
        handleComplete,
        updateField,
        handleVideoTypeToggle,
        authLoading
    };
};
