// Common API response types
export interface ApiResponse<T = unknown> {
    data: T;
    message?: string;
    success: boolean;
}

export interface ApiError {
    message: string;
    code?: string;
    status?: number;
}

// User types
import type { ReactNode } from 'react';

export interface User {
    id: string;
    email: string;
    username?: string | null;
    is_active: boolean;
    is_superuser: boolean;
    created_at: string;
    avatar?: string;
    tier?: string;
    role?: string;
    user_role?: string;
    onboarding_completed?: boolean;
    referral_source?: string;
    full_name?: string;
    is_unlimited?: boolean;
}

export interface LoginCredentials {
    username: string;
    password: string;
    remember_me?: boolean;
}

export interface RegisterCredentials {
    username?: string;
    email: string;
    password: string;
    tier?: 'free' | 'pro';
}

export interface AuthResponse {
    access_token: string;
    refresh_token: string;
    user?: User;
    needs_username?: boolean;
    needs_onboarding?: boolean;
}

export interface UserProfileUpdate {
    email?: string;
    username?: string;
    full_name?: string;
}

// Admin Types
export interface SystemMetrics {
    total_users: number;
    active_users: number;
    daily_active_users: number;
    total_jobs: number;
    total_videos_processed: number;
    total_duration_minutes: number;
    total_errors: number;
    queue_status: QueueStatus;
}

export interface QueueStatus {
    pending: number;
    processing: number;
    completed: number;
    failed: number;
    total_active: number;
}

export interface ErrorLog {
    timestamp: string;
    level: string;
    message: string;
    logger_name?: string;
}

export interface UserList {
    users: User[];
    total: number;
    page: number;
    size: number;
    pages: number;
}

// Component prop types
export interface ButtonProps {
    children: ReactNode;
    variant?: 'primary' | 'secondary' | 'danger' | 'outline';
    size?: 'sm' | 'md' | 'lg';
    loading?: boolean;
    disabled?: boolean;
    outline?: boolean;
    onClick?: () => void;
    type?: 'button' | 'submit' | 'reset';
    className?: string;
    'data-testid'?: string;
    title?: string;
}

export interface InputProps {
    label?: string;
    type?: string;
    value?: string;
    defaultValue?: string;
    onChange?: (value: string) => void;
    placeholder?: string;
    error?: string;
    disabled?: boolean;
    required?: boolean;
    className?: string;
    'data-testid'?: string;
}

export interface CardProps {
    children: React.ReactNode;
    title?: string;
    className?: string;
    onClick?: () => void;
    id?: string;
}

export interface ModalProps {
    isOpen: boolean;
    onClose: () => void;
    title?: string;
    children: React.ReactNode;
    size?: 'sm' | 'md' | 'lg';
}

export * from './job';
