import { useState } from 'react';
import Button from './Button';
import { downloadPDF } from '../utils/download';

interface DownloadButtonProps {
    jobId: string;
    variant?: 'primary' | 'secondary' | 'danger';
    size?: 'sm' | 'md' | 'lg';
    className?: string;
    onSuccess?: (filename: string) => void;
    onError?: (error: Error) => void;
}

const DownloadButton = ({
    jobId,
    variant = 'primary',
    size = 'md',
    className = '',
    onSuccess,
    onError,
}: DownloadButtonProps) => {
    const [downloading, setDownloading] = useState(false);
    const [progress, setProgress] = useState(0);
    const [error, setError] = useState<string | null>(null);
    const [success, setSuccess] = useState(false);

    const handleDownload = async () => {
        setDownloading(true);
        setProgress(0);
        setError(null);
        setSuccess(false);

        try {
            const filename = await downloadPDF(jobId, (progressValue) => {
                setProgress(progressValue);
            });

            setSuccess(true);
            if (onSuccess) {
                onSuccess(filename);
            }

            // Reset success state after 3 seconds
            setTimeout(() => {
                setSuccess(false);
            }, 3000);
        } catch (err) {
            const errorMessage = err instanceof Error ? err.message : 'Download failed';
            setError(errorMessage);
            if (onError) {
                onError(err instanceof Error ? err : new Error(errorMessage));
            }

            // Clear error after 5 seconds
            setTimeout(() => {
                setError(null);
            }, 5000);
        } finally {
            setDownloading(false);
            setProgress(0);
        }
    };

    return (
        <div className="relative inline-block">
            <Button
                onClick={handleDownload}
                variant={variant}
                size={size}
                loading={downloading}
                disabled={downloading}
                className={className}
            >
                {downloading ? (
                    <span className="flex items-center gap-2">
                        <svg className="animate-spin h-4 w-4" fill="none" viewBox="0 0 24 24">
                            <circle
                                className="opacity-25"
                                cx="12"
                                cy="12"
                                r="10"
                                stroke="currentColor"
                                strokeWidth="4"
                            />
                            <path
                                className="opacity-75"
                                fill="currentColor"
                                d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                            />
                        </svg>
                        <span>{progress}%</span>
                    </span>
                ) : success ? (
                    <span className="flex items-center gap-2">
                        <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M5 13l4 4L19 7" />
                        </svg>
                        <span>Downloaded!</span>
                    </span>
                ) : (
                    <span className="flex items-center gap-2">
                        <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path
                                strokeLinecap="round"
                                strokeLinejoin="round"
                                strokeWidth="2"
                                d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
                            />
                        </svg>
                        <span>PDF</span>
                    </span>
                )}
            </Button>

            {/* Progress Bar */}
            {downloading && progress > 0 && (
                <div className="absolute bottom-0 left-0 right-0 h-1 bg-gray-200 dark:bg-gray-700 rounded-b overflow-hidden">
                    <div
                        className="h-full bg-blue-600 transition-all duration-300"
                        style={{ width: `${progress}%` }}
                    />
                </div>
            )}

            {/* Error Message */}
            {error && (
                <div className="absolute top-full left-0 right-0 mt-2 p-2 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded text-xs text-red-600 dark:text-red-400 shadow-lg z-10 fade-in">
                    <div className="flex items-start gap-2">
                        <svg className="h-4 w-4 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                            <path
                                fillRule="evenodd"
                                d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                                clipRule="evenodd"
                            />
                        </svg>
                        <span>{error}</span>
                    </div>
                </div>
            )}
        </div>
    );
};

export default DownloadButton;
