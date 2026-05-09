import { useState, useEffect, useCallback, lazy, Suspense } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import VideoInput from '../components/VideoInput';

const StatusTracker = lazy(() => import('../components/StatusTracker'));
const TutorialViewer = lazy(() => import('../components/TutorialViewer'));

import { videoService } from '../services/video';
import { notification } from '../services/notification';
import { useAuth } from '../hooks/useAuth';
import type { JobStatusResponse, ApiError } from '../types';
import Button from '../components/Button';
import Tooltip from '../components/Tooltip';

const CreateTutorial = () => {
    const navigate = useNavigate();
    const { isAuthenticated } = useAuth();
    const [searchParams] = useSearchParams();
    const jobIdParam = searchParams.get('jobId');

    const [currentJobId, setCurrentJobId] = useState<string | null>(jobIdParam);
    const [jobStatus, setJobStatus] = useState<JobStatusResponse | null>(null);
    const [loading, setLoading] = useState(false);
    const [isPolling, setIsPolling] = useState(false);
    const [showSuccess, setShowSuccess] = useState(false);
    const [lastUrl, setLastUrl] = useState<string>('');

    // Handle initial jobId from URL (e.g., when viewing from dashboard)
    useEffect(() => {
        if (jobIdParam) {
            setCurrentJobId(jobIdParam);
            setJobStatus({
                job_id: jobIdParam,
                status: 'completed',
                progress: 100
            });
        }
    }, [jobIdParam]);

    const handleVideoSubmit = async (url: string) => {
        setLoading(true);
        setLastUrl(url);
        setShowSuccess(false);
        setJobStatus(null);
        setCurrentJobId(null);

        try {
            const { job_id } = await videoService.processVideo(url);
            setCurrentJobId(job_id);
            setIsPolling(true);
            setJobStatus({
                job_id,
                status: 'pending',
                message: 'Initializing conversion...',
                progress: 0
            });
            notification.success('Tutorial generation started successfully!');
        } catch (err: unknown) {
            const error = err as ApiError;
            console.error('Failed to start video processing:', error);
            // api.ts returns a normalized ApiError with .message already set to the detail
            const message = error.message || 'Failed to start tutorial generation';
            notification.error(message);
        } finally {
            setLoading(false);
        }
    };

    const checkStatus = useCallback(async () => {
        if (!currentJobId || !isAuthenticated) return;
        try {
            const status = await videoService.getJobStatus(currentJobId);

            // Force progress to 100% if completed
            if (status.status === 'completed') {
                status.progress = 100;
            }

            setJobStatus(status);

            if (status.status === 'completed') {
                setIsPolling(false);
                setShowSuccess(true);
                notification.success('Tutorial generation completed! Rendering viewer...');
                setTimeout(() => {
                    setShowSuccess(false);
                }, 4000);
            } else if (status.status === 'failed') {
                setIsPolling(false);
                const errorMsg = (status as JobStatusResponse & { error?: string }).error || 'Tutorial generation failed';
                notification.error(errorMsg);
            }
        } catch (error) {
            console.error('Failed to check status:', error);
            // Don't stop polling on single error, might be transient
        }
    }, [currentJobId, isAuthenticated]);

    useEffect(() => {
        let intervalId: ReturnType<typeof setInterval>;
        if (isPolling && currentJobId && isAuthenticated) {
            checkStatus();
            intervalId = setInterval(checkStatus, 2000);
        }
        return () => {
            if (intervalId) clearInterval(intervalId);
        };
    }, [isPolling, currentJobId, checkStatus, isAuthenticated]);

    const handleReset = () => {
        setCurrentJobId(null);
        setJobStatus(null);
        setIsPolling(false);
        setShowSuccess(false);
        navigate('/create-tutorial', { replace: true });
    };

    return (
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 min-h-screen">
            <div className="mb-10 flex items-center justify-between">
                <div>
                    <Button
                        variant="secondary"
                        outline
                        onClick={() => navigate('/dashboard')}
                        className="mb-4 flex items-center gap-2 text-sm font-medium text-[var(--text-primary)] hover:text-[var(--accent-primary)] border-[var(--border-color)] hover:bg-[var(--bg-card)]"
                    >
                        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
                        </svg>
                        Back to Dashboard
                    </Button>
                    <h1 className="text-3xl font-extrabold text-[var(--text-primary)] tracking-tight flex items-center gap-3">
                        {currentJobId ? 'Processing Video' : 'Create New Tutorial'}
                        {!currentJobId && <Tooltip content="Enter a valid YouTube URL (e.g. https://youtube.com/watch?v=...) to convert it into a step-by-step document." />}
                    </h1>
                </div>
            </div>

            <div className="max-w-4xl mx-auto">
                {(!currentJobId && !showSuccess) && (
                    <div className="slide-in">
                        <VideoInput onSubmit={handleVideoSubmit} loading={loading} />
                    </div>
                )}

                {(currentJobId && jobStatus && (jobStatus.status !== 'completed' || showSuccess)) && (
                    <div className="fade-in">
                        <Suspense fallback={<div className="h-64 bg-[var(--bg-secondary)] rounded-2xl animate-pulse" />}>
                            <StatusTracker
                                status={jobStatus}
                                onCancel={() => handleReset()}
                                onRetry={() => handleVideoSubmit(lastUrl)}
                            />
                        </Suspense>
                    </div>
                )}

                {currentJobId && jobStatus && jobStatus.status === 'completed' && !showSuccess && (
                    <div className="fade-in">
                        <Suspense fallback={<div className="h-96 bg-[var(--bg-secondary)] rounded-2xl animate-pulse" />}>
                            <TutorialViewer jobId={currentJobId} onReset={handleReset} />
                        </Suspense>
                    </div>
                )}
            </div>
        </div>
    );
};

export default CreateTutorial;
