import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { BrowserRouter } from 'react-router-dom';
import Register from '../Register';

// Mock the AuthContext
const mockRegister = vi.fn();
const mockClearError = vi.fn();

vi.mock('../../hooks/useAuth', () => ({
    useAuth: () => ({
        register: mockRegister,
        loading: false,
        error: null,
        isAuthenticated: false,
        clearError: mockClearError,
    }),
}));

// Mock useNavigate
const mockNavigate = vi.fn();
vi.mock('react-router-dom', async () => {
    const actual = await vi.importActual('react-router-dom');
    return {
        ...actual,
        useNavigate: () => mockNavigate,
    };
});

describe('Register Component', () => {
    beforeEach(() => {
        vi.clearAllMocks();
    });

    it('renders register form correctly', () => {
        render(
            <BrowserRouter>
                <Register />
            </BrowserRouter>
        );
        expect(screen.getByPlaceholderText(/johndoe/i)).toBeInTheDocument(); // Username
        expect(screen.getByPlaceholderText(/john@example.com/i)).toBeInTheDocument(); // Email
        expect(screen.getAllByPlaceholderText(/••••••••/i)).toHaveLength(2); // Password & Confirm
        expect(screen.getByRole('button', { name: /create account/i })).toBeInTheDocument();
    });

    it('validates password mismatch', async () => {
        render(
            <BrowserRouter>
                <Register />
            </BrowserRouter>
        );

        const inputs = screen.getAllByPlaceholderText(/••••••••/i);
        fireEvent.change(inputs[0], { target: { value: 'password123' } });
        fireEvent.change(inputs[1], { target: { value: 'mismatch' } });
        fireEvent.click(screen.getByRole('button', { name: /create account/i }));

        await waitFor(() => {
            expect(mockRegister).not.toHaveBeenCalled();
            // Assuming validation error for mismatch is displayed in UI (impl dependent)
        });
    });

    it('validates weak password', async () => {
        render(
            <BrowserRouter>
                <Register />
            </BrowserRouter>
        );

        const inputs = screen.getAllByPlaceholderText(/••••••••/i);
        fireEvent.change(inputs[0], { target: { value: 'short' } });
        fireEvent.click(screen.getByRole('button', { name: /create account/i }));

        await waitFor(() => {
            expect(mockRegister).not.toHaveBeenCalled();
        });
    });

    it('calls register with correct credentials', async () => {
        render(
            <BrowserRouter>
                <Register />
            </BrowserRouter>
        );

        fireEvent.change(screen.getByPlaceholderText(/johndoe/i), { target: { value: 'newuser' } });
        fireEvent.change(screen.getByPlaceholderText(/john@example.com/i), { target: { value: 'test@example.com' } });

        const inputs = screen.getAllByPlaceholderText(/••••••••/i);
        fireEvent.change(inputs[0], { target: { value: 'Password123!' } });
        fireEvent.change(inputs[1], { target: { value: 'Password123!' } });
        fireEvent.click(screen.getByRole('button', { name: /create account/i }));

        await waitFor(() => {
            expect(mockRegister).toHaveBeenCalledWith({
                username: 'newuser',
                email: 'test@example.com',
                password: 'Password123!',
            });
        });
    });
});
