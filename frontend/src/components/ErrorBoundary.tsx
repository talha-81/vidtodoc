import { Component } from 'react';
import type { ErrorInfo, ReactNode } from 'react';

interface Props {
    children: ReactNode;
    fallback?: ReactNode;
}

interface State {
    hasError: boolean;
    error?: Error;
}

class ErrorBoundary extends Component<Props, State> {
    constructor(props: Props) {
        super(props);
        this.state = { hasError: false };
    }

    static getDerivedStateFromError(error: Error): State {
        return { hasError: true, error };
    }

    componentDidCatch(error: Error, errorInfo: ErrorInfo) {
        console.error('Error caught by boundary:', error, errorInfo);
    }

    render() {
        if (this.state.hasError) {
            if (this.props.fallback) {
                return this.props.fallback;
            }

            return (
                <div className="min-h-screen flex items-center justify-center bg-[var(--bg-primary)] p-4">
                    <div className="bg-[var(--bg-secondary)] border border-[var(--border-color)] rounded-3xl shadow-2xl p-10 max-w-lg w-full text-center fade-in">
                        <div className="w-24 h-24 bg-red-500/10 rounded-full flex items-center justify-center mx-auto mb-8 animate-pulse">
                            <svg className="w-12 h-12 text-red-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                            </svg>
                        </div>

                        <h2 className="text-3xl font-black text-[var(--text-primary)] mb-4 tracking-tight">
                            Critical System Error
                        </h2>

                        <p className="text-[var(--text-secondary)] mb-8 leading-relaxed">
                            A component has crashed unexpectedly. We've logged the error and our engineers will investigate.
                        </p>

                        {this.state.error && (
                            <div className="mb-8 text-left">
                                <details className="group">
                                    <summary className="cursor-pointer text-sm font-bold text-[var(--accent-primary)] hover:text-[var(--accent-hover)] transition-colors list-none flex items-center gap-2">
                                        <span className="group-open:rotate-90 transition-transform">▶</span> Technical Details
                                    </summary>
                                    <div className="mt-4 p-4 bg-black/20 rounded-xl border border-white/5 font-mono text-xs text-red-400 overflow-auto max-h-40">
                                        {this.state.error.message}
                                        <br />
                                        <span className="text-gray-500 opacity-50">{this.state.error.stack?.split('\n')[1]}</span>
                                    </div>
                                </details>
                            </div>
                        )}

                        <div className="flex flex-col sm:flex-row gap-4">
                            <button
                                onClick={() => window.location.reload()}
                                className="flex-1 bg-[var(--accent-primary)] text-white py-4 px-6 rounded-2xl font-black hover:bg-[var(--accent-hover)] transition-all shadow-lg shadow-emerald-500/20 active:scale-95"
                            >
                                Reload Application
                            </button>
                            <button
                                onClick={() => window.location.href = '/'}
                                className="flex-1 bg-white/5 text-[var(--text-primary)] py-4 px-6 rounded-2xl font-black border border-white/10 hover:bg-white/10 transition-all active:scale-95"
                            >
                                Return Home
                            </button>
                        </div>
                    </div>
                </div>
            );
        }

        return this.props.children;
    }
}

export default ErrorBoundary;
