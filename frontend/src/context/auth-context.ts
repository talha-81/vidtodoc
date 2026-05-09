import { createContext } from 'react';
import type { AuthState } from './authReducer';
import type { LoginCredentials, RegisterCredentials } from '../types';
import type { TokenResponse } from '../services/auth';

export interface AuthContextType extends AuthState {
    login: (credentials: LoginCredentials) => Promise<TokenResponse>;
    register: (credentials: RegisterCredentials) => Promise<void>;
    logout: () => void;
    clearError: () => void;
    refetchUser: () => Promise<void>;
    resendVerification: (email: string) => Promise<{ message: string }>;
}

export const AuthContext = createContext<AuthContextType | undefined>(undefined);
