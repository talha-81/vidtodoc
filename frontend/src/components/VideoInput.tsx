import { useState } from 'react';
import { Link } from 'react-router-dom';
import type { FormEvent } from 'react';
import Button from './Button';
import Input from './Input';
import Card from './Card';

interface VideoInputProps {
    onSubmit: (url: string) => Promise<void>;
    loading?: boolean;
}

const VideoInput = ({ onSubmit, loading = false }: VideoInputProps) => {
    const [url, setUrl] = useState('');
    const [error, setError] = useState('');

    const validateUrl = (value: string) => {
        if (!value) return 'URL is required';

        const youtubeRegex = /^(https?:\/\/)?(www\.)?(youtube\.com|youtu\.be)\/(watch\?v=|embed\/|v\/|.+\?v=)?([^&=%?]{11})/;
        if (!youtubeRegex.test(value)) {
            return 'Please enter a valid YouTube video URL';
        }
        return '';
    };

    const handleSubmit = async (e: FormEvent) => {
        e.preventDefault();
        const validationError = validateUrl(url);
        if (validationError) {
            setError(validationError);
            return;
        }
        setError('');
        try {
            await onSubmit(url);
        } catch {
            setError('An unexpected error occurred. Please try again.');
        }
    };

    return (
        <Card className="max-w-2xl mx-auto shadow-xl border-t-4 border-[var(--accent-primary)] bg-[var(--bg-card)]">
            <div className="flex items-center gap-3 mb-6">
                <div className="bg-[var(--accent-primary)]/10 p-2 rounded-lg text-[var(--accent-primary)]">
                    <svg className="w-8 h-8" fill="currentColor" viewBox="0 0 24 24">
                        <path d="M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.377.505 9.377.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z" />
                    </svg>
                </div>
                <div>
                    <h2 className="text-2xl font-black text-[var(--text-primary)]">Create New Tutorial</h2>
                    <p className="text-[var(--text-secondary)] text-sm">Convert any YouTube video into a structured guide</p>
                </div>
            </div>

            <form onSubmit={handleSubmit} className="space-y-6">
                <div className="relative group">
                    <Input
                        label="YouTube URL"
                        value={url}
                        onChange={(val) => {
                            setUrl(val);
                            if (error) setError('');
                        }}
                        placeholder="https://www.youtube.com/watch?v=dQw4w9WgXcQ"
                        error={error}
                        disabled={loading}
                        className="pl-10 h-14 text-lg"
                        data-testid="video-url-input"
                    />
                    <div className="absolute left-3 top-[42px] text-[var(--text-secondary)] group-focus-within:text-[var(--accent-primary)] transition-colors">
                        <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101" />
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M14.828 14.828a4 4 0 015.656 0l4 4a4 4 0 01-5.656 5.656l-1.102-1.101" />
                        </svg>
                    </div>
                </div>

                <div className="bg-[var(--accent-primary)]/5 p-4 rounded-xl flex items-start gap-3 border border-[var(--accent-primary)]/10">
                    <svg className="w-5 h-5 text-[var(--accent-primary)] mt-0.5 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                    <p className="text-sm text-[var(--text-primary)]/80">
                        For the best results, use videos with clear audio and visual instructions. Processing typically takes 2-5 minutes depending on length.
                    </p>
                </div>

                <Button
                    type="submit"
                    variant="primary"
                    loading={loading}
                    className="w-full h-14 text-lg font-bold shadow-lg shadow-[var(--accent-primary)]/20 hover:shadow-[var(--accent-primary)]/40 transform active:scale-[0.98] transition-all"
                    data-testid="video-submit-button"
                >
                    {loading ? 'Analyzing Video...' : 'Generate Tutorial'}
                </Button>

                <div className="mt-4 text-center">
                    <p className="text-sm text-[var(--text-secondary)]">
                        Want unlimited tutorials?{' '}
                        <Link
                            to="/settings"
                            className="text-[var(--accent-primary)] font-bold hover:underline"
                        >
                            Add your own API key
                        </Link>
                    </p>
                </div>
            </form>
        </Card>
    );
};

export default VideoInput;
