import { useState, useEffect } from 'react';
import Card from './Card';
import Button from './Button';
import DownloadButton from './DownloadButton';
import Modal from './Modal';
import { videoService } from '../services/video';
import type { TutorialData } from '../types/job';

interface TutorialViewerProps {
    jobId: string;
    onReset: () => void;
    onDelete?: () => void;
}

const TutorialViewer = ({ jobId, onReset, onDelete }: TutorialViewerProps) => {
    const [tutorial, setTutorial] = useState<TutorialData | null>(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const [showDeleteModal, setShowDeleteModal] = useState(false);
    const [imageErrors, setImageErrors] = useState<Set<number>>(new Set());

    const [remainingTutorials, setRemainingTutorials] = useState<number | null>(null);

    useEffect(() => {
        const fetchTutorial = async () => {
            try {
                setLoading(true);
                const [data, analyticsData] = await Promise.all([
                    videoService.getTutorialData(jobId),
                    videoService.getAnalyticsData()
                ]);
                setTutorial(data);
                setRemainingTutorials(analyticsData?.quotas?.tutorials?.remaining || 0);
            } catch (err) {
                setError('Failed to load tutorial data. Please try again.');
                console.error('Error fetching tutorial:', err);
            } finally {
                setLoading(false);
            }
        };

        fetchTutorial();
    }, [jobId]);

    const [deleting, setDeleting] = useState(false);

    const handleDelete = () => {
        setShowDeleteModal(true);
    };

    const confirmDelete = async () => {
        setDeleting(true);
        try {
            await videoService.deleteJob(jobId);
            setShowDeleteModal(false);
            // Call onDelete callback if provided
            if (onDelete) {
                onDelete();
            } else {
                // Default: navigate back to dashboard
                onReset();
            }
        } catch (error) {
            console.error('Delete failed:', error);
            alert('Failed to delete tutorial. Please try again.');
        } finally {
            setDeleting(false);
        }
    };

    const formatTimestamp = (seconds: number | null | undefined): string => {
        if (seconds === null || seconds === undefined || isNaN(seconds)) {
            return '0:00';
        }
        const mins = Math.floor(seconds / 60);
        const secs = Math.floor(seconds % 60);
        return `${mins}:${secs.toString().padStart(2, '0')}`;
    };

    const handleImageError = (stepNumber: number) => {
        setImageErrors(prev => new Set(prev).add(stepNumber));
    };

    const scrollToStep = (stepNumber: number) => {
        const element = document.getElementById(`step-${stepNumber}`);
        if (element) {
            element.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
    };

    if (loading) {
        return (
            <div className="max-w-4xl mx-auto space-y-6">
                {/* Loading Skeleton */}
                <Card className="animate-pulse">
                    <div className="h-8 bg-gray-200 dark:bg-gray-700 rounded w-3/4 mb-4"></div>
                    <div className="h-4 bg-gray-200 dark:bg-gray-700 rounded w-full mb-2"></div>
                    <div className="h-4 bg-gray-200 dark:bg-gray-700 rounded w-5/6"></div>
                </Card>
                {[1, 2, 3].map((i) => (
                    <Card key={i} className="animate-pulse">
                        <div className="h-6 bg-gray-200 dark:bg-gray-700 rounded w-1/2 mb-4"></div>
                        <div className="h-48 bg-gray-200 dark:bg-gray-700 rounded mb-4"></div>
                        <div className="h-4 bg-gray-200 dark:bg-gray-700 rounded w-full mb-2"></div>
                        <div className="h-4 bg-gray-200 dark:bg-gray-700 rounded w-4/5"></div>
                    </Card>
                ))}
            </div>
        );
    }

    if (error || !tutorial) {
        return (
            <Card className="max-w-2xl mx-auto text-center">
                <div className="py-8">
                    <div className="mx-auto flex items-center justify-center h-12 w-12 rounded-full bg-red-100 dark:bg-red-900/30 mb-4">
                        <svg className="h-6 w-6 text-red-600 dark:text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M6 18L18 6M6 6l12 12" />
                        </svg>
                    </div>
                    <h3 className="text-lg font-medium text-gray-900 dark:text-white mb-2">Error Loading Tutorial</h3>
                    <p className="text-sm text-gray-500 dark:text-gray-400 mb-6">{error}</p>
                    <Button onClick={onReset} variant="primary">
                        Go Back
                    </Button>
                </div>
            </Card>
        );
    }

    return (
        <div className="max-w-4xl mx-auto space-y-6">
            {/* Header Section */}
            <Card className="bg-gradient-to-r from-blue-50 to-indigo-50 dark:from-blue-900/10 dark:to-indigo-900/10 border-blue-100 dark:border-blue-900/20">
                <div className="flex justify-between items-start mb-4">
                    <div className="flex-1">
                        <h1 className="text-3xl font-black text-[var(--text-primary)] mb-2">{tutorial.title}</h1>
                        {tutorial.description && (
                            <p className="text-lg text-[var(--text-secondary)] mb-3">{tutorial.description}</p>
                        )}
                        {tutorial.summary && (
                            <p className="text-sm text-[var(--text-secondary)] italic border-l-4 border-[var(--accent-primary)] pl-4">
                                {tutorial.summary}
                            </p>
                        )}
                    </div>
                </div>

                <div className="flex items-center justify-between mt-6 pt-6 border-t border-[var(--border-color)]">
                    <div className="flex items-center gap-2 text-sm text-[var(--text-secondary)]">
                        <svg className="w-5 h-5 text-[var(--accent-primary)]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                        </svg>
                        <span className="font-bold">{tutorial.total_steps} Steps</span>
                    </div>

                    <div className="flex gap-3">
                        <DownloadButton
                            jobId={jobId}
                            variant="primary"
                            size="sm"
                            onSuccess={(filename) => console.log(`Downloaded: ${filename}`)}
                            onError={(error) => console.error('Download failed:', error)}
                        />
                        <Button
                            onClick={() => {
                                if (remainingTutorials === 0) {
                                    alert('You have 0 tutorials remaining. Please upgrade your plan or wait for renewal.');
                                    return;
                                }
                                onReset();
                            }}
                            variant="secondary"
                            size="sm"
                            outline
                            disabled={remainingTutorials === 0}
                            title={remainingTutorials === 0 ? "No tutorials remaining" : "Create another tutorial"}
                            className="flex items-center gap-2 text-[var(--text-primary)] font-medium hover:text-[var(--accent-primary)] border-[var(--border-color)] disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                            Create Another
                        </Button>
                        {onDelete && (
                            <Button onClick={handleDelete} variant="danger" size="sm" outline>
                                <svg className="w-4 h-4 mr-2 inline" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                                </svg>
                                Delete
                            </Button>
                        )}
                    </div>
                </div>
            </Card >

            {/* Table of Contents */}
            < Card >
                <h2 className="text-xl font-semibold text-[var(--text-primary)] mb-4">Table of Contents</h2>
                <div className="space-y-2">
                    {tutorial.steps.map((step) => (
                        <button
                            key={step.step_number}
                            onClick={() => scrollToStep(step.step_number)}
                            className="w-full text-left px-4 py-2 rounded-xl hover:bg-[var(--accent-primary)]/5 transition-all flex items-center gap-3 group"
                        >
                            <span className="flex-shrink-0 w-8 h-8 rounded-full bg-[var(--accent-primary)]/10 text-[var(--accent-primary)] font-bold flex items-center justify-center text-sm group-hover:bg-[var(--accent-primary)] group-hover:text-white transition-all shadow-sm">
                                {step.step_number}
                            </span>
                            <div className="flex-1">
                                <p className="font-medium text-[var(--text-primary)] group-hover:text-blue-600 dark:group-hover:text-blue-400 transition-colors">
                                    {step.title}
                                </p>
                            </div>
                            <span className="text-sm text-[var(--text-secondary)] font-mono">
                                {formatTimestamp(step.timestamp_seconds)}
                            </span>
                        </button>
                    ))}
                </div>
            </Card>

            {/* Tutorial Steps */}
            <div className="space-y-6">
                {tutorial.steps.map((step) => (
                    <Card
                        key={step.step_number}
                        id={`step-${step.step_number}`}
                        className="scroll-mt-6 hover:shadow-lg transition-shadow"
                    >
                        {/* Step Header */}
                        <div className="flex items-start gap-4 mb-4">
                            <div className="flex-shrink-0 w-12 h-12 rounded-2xl bg-gradient-to-br from-blue-500 to-indigo-600 text-white font-black flex items-center justify-center text-lg shadow-lg shadow-blue-500/20">
                                {step.step_number}
                            </div>
                            <div className="flex-1">
                                <h3 className="text-xl font-bold text-[var(--text-primary)] mb-2">
                                    {step.title}
                                </h3>
                                <a
                                    href={`#timestamp-${step.timestamp}`}
                                    className="inline-flex items-center gap-1 text-sm text-[var(--accent-primary)] hover:text-[var(--accent-hover)] font-bold group"
                                    onClick={(e) => {
                                        e.preventDefault();
                                        // In a real app, this would open the video at this timestamp
                                        console.log(`Jump to timestamp: ${step.timestamp}s`);
                                    }}
                                >
                                    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                                        <path d="M10 18a8 8 0 100-16 8 8 0 000 16zM9.555 7.168A1 1 0 008 8v4a1 1 0 001.555.832l3-2a1 1 0 000-1.664l-3-2z" />
                                    </svg>
                                    <span className="group-hover:underline">
                                        {formatTimestamp(step.timestamp_seconds)}
                                    </span>
                                </a>
                            </div>
                        </div>

                        {/* Step Image */}
                        {step.image_path && !imageErrors.has(step.step_number) && (
                            <div className="mb-4 rounded-lg overflow-hidden bg-gray-100 dark:bg-gray-700">
                                <img
                                    src={videoService.getImageUrl(step.image_path)}
                                    alt={`Step ${step.step_number}: ${step.title}`}
                                    className="w-full h-auto object-contain max-h-96 transition-opacity duration-300"
                                    onError={() => handleImageError(step.step_number)}
                                    onLoad={(e) => e.currentTarget.classList.add('loaded')}
                                    loading="lazy"
                                />
                            </div>
                        )}

                        {/* Step Description */}
                        {/* Step Description */}
                        <div className="p-6 rounded-2xl bg-gray-50/80 dark:bg-white/5 border border-transparent/10">
                            <div className="space-y-4">
                                {step.description.split(/(?:\. |\n)/).filter(point => point.trim().length > 0).map((point, idx) => (
                                    <div key={idx} className="group/item flex items-start gap-4">
                                        <div className="flex-shrink-0 mt-0.5 w-6 h-6 rounded-full bg-[var(--accent-primary)]/10 flex items-center justify-center text-[var(--accent-primary)] group-hover/item:bg-[var(--accent-primary)] group-hover/item:text-white transition-all duration-300 shadow-sm">
                                            <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="3">
                                                <path strokeLinecap="round" strokeLinejoin="round" d="M5 12h14m-7-7l7 7-7 7" />
                                            </svg>
                                        </div>
                                        <p className="text-[var(--text-primary)] leading-relaxed text-base font-medium pt-0.5">
                                            {point.trim().replace(/\.$/, '')}
                                        </p>
                                    </div>
                                ))}
                            </div>
                        </div>
                    </Card>
                ))
                }
            </div >

            {/* Transcript Section (Collapsible) */}
            {
                tutorial.transcript && (
                    <Card>
                        <details className="group">
                            <summary className="cursor-pointer list-none flex items-center justify-between font-bold text-[var(--text-primary)] hover:text-[var(--accent-primary)] transition-colors">
                                <span className="text-lg">Full Transcript</span>
                                <svg
                                    className="w-5 h-5 transition-transform group-open:rotate-180"
                                    fill="none"
                                    viewBox="0 0 24 24"
                                    stroke="currentColor"
                                >
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 9l-7 7-7-7" />
                                </svg>
                            </summary>
                            <div className="mt-4 pt-4 border-t border-gray-200 dark:border-gray-700">
                                <p className="text-sm text-[var(--text-secondary)] leading-relaxed whitespace-pre-wrap">
                                    {tutorial.transcript}
                                </p>
                            </div>
                        </details>
                    </Card>
                )
            }

            {/* Delete Confirmation Modal */}
            <Modal
                isOpen={showDeleteModal}
                onClose={() => setShowDeleteModal(false)}
                title="Delete Tutorial"
            >
                <div className="space-y-4">
                    <p className="text-gray-600 dark:text-gray-300">
                        Are you sure you want to delete this tutorial? This action cannot be undone.
                    </p>
                    <div className="flex gap-3 justify-end">
                        <Button onClick={() => setShowDeleteModal(false)} variant="secondary" outline disabled={deleting}>
                            Cancel
                        </Button>
                        <Button onClick={confirmDelete} variant="danger" loading={deleting}>
                            Delete
                        </Button>
                    </div>
                </div>
            </Modal>
        </div >
    );
};

export default TutorialViewer;
