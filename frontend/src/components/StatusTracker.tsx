import type { JobStatusResponse } from '../types/job';
import Card from './Card';
import ProgressMilestones from './ProgressMilestones';
import SuccessAnimation from './SuccessAnimation';
import Button from './Button';

interface StatusTrackerProps {
    status: JobStatusResponse;
    onRetry?: () => void;
    onCancel?: () => void;
}

const StatusTracker = ({ status, onRetry, onCancel }: StatusTrackerProps) => {
    const isFailed = status.status === 'failed';
    const isCompleted = status.status === 'completed';

    const getStatusLabel = () => {
        switch (status.status) {
            case 'pending': return 'Waiting in queue...';
            case 'downloading': return 'Downloading video assets...';
            case 'transcribing': return 'Transcribing audio to text...';
            case 'structuring': return 'Organizing steps and content...';
            case 'generating': return 'Finalizing frames and PDF...';
            case 'completed': return 'Tutorial generation successful!';
            case 'failed': return 'Generation process failed.';
            default: return 'Working on your tutorial...';
        }
    };

    return (
        <Card className={`max-w-3xl mx-auto shadow-2xl transition-all duration-500 overflow-hidden relative ${isFailed ? 'border-red-200 dark:border-red-900/30 bg-red-50 dark:bg-red-900/10' :
            isCompleted ? 'border-green-200 dark:border-green-900/30 bg-white dark:bg-gray-800' :
                'bg-white dark:bg-gray-800/80 backdrop-blur-sm border border-gray-100 dark:border-gray-700'
            } rounded-3xl`}>

            {/* Background Decoration */}
            {!isFailed && !isCompleted && (
                <div className="absolute top-0 right-0 -mt-20 -mr-20 w-80 h-80 bg-blue-500/10 rounded-full blur-3xl animate-pulse" />
            )}
            {!isFailed && !isCompleted && (
                <div className="absolute bottom-0 left-0 -mb-20 -ml-20 w-80 h-80 bg-purple-500/10 rounded-full blur-3xl animate-pulse delay-700" />
            )}

            {isCompleted ? (
                <SuccessAnimation />
            ) : (
                <div className="space-y-10 py-8 px-6 relative z-10">
                    <div className="text-center space-y-3">
                        <h3 className={`text-3xl font-black tracking-tight ${isFailed ? 'text-red-600 dark:text-red-400' : 'text-transparent bg-clip-text bg-gradient-to-r from-gray-900 to-gray-600 dark:from-white dark:to-gray-300'}`}>
                            {isFailed ? 'Oh no! Something went wrong' : 'Crafting Your Tutorial'}
                        </h3>
                        <p className="text-gray-500 dark:text-gray-400 font-medium text-lg">
                            {isFailed && status.error ? status.error : getStatusLabel()}
                        </p>
                    </div>

                    {!isFailed && <ProgressMilestones currentStatus={status.status} />}

                    <div className="space-y-6 max-w-xl mx-auto w-full">
                        {/* Progress Bar Container */}
                        <div className="relative group">
                            <div className="flex justify-between text-xs font-bold text-gray-400 dark:text-gray-500 mb-2 uppercase tracking-widest">
                                <span>Progress</span>
                                <span>{status.progress || 0}%</span>
                            </div>
                            <div className="w-full bg-gray-100 dark:bg-gray-700/50 rounded-full h-5 overflow-hidden shadow-inner border border-gray-100 dark:border-gray-600">
                                <div
                                    className={`h-full transition-all duration-1000 ease-out relative ${isFailed ? 'bg-red-500' : 'bg-gradient-to-r from-blue-600 via-indigo-600 to-purple-600'
                                        }`}
                                    style={{ width: `${status.progress || 0}%` }}
                                >
                                    {/* Shimmer Effect */}
                                    {!isFailed && !isCompleted && (
                                        <div className="absolute inset-0 bg-white/30 animate-shimmer"
                                            style={{ background: 'linear-gradient(90deg, transparent, rgba(255,255,255,0.4), transparent)', backgroundSize: '200% 100%' }} />
                                    )}
                                </div>
                            </div>
                        </div>

                        {status.message && (
                            <div className={`p-4 rounded-2xl text-sm font-medium border backdrop-blur-md ${isFailed ? 'bg-red-100/50 dark:bg-red-900/20 border-red-200 dark:border-red-800 text-red-700 dark:text-red-300' : 'bg-blue-50/50 dark:bg-blue-900/10 border-blue-100 dark:border-blue-800/30 text-blue-700 dark:text-blue-300'
                                } shadow-sm`}>
                                <div className="flex gap-3 justify-center items-center">
                                    {isFailed ? (
                                        <svg className="w-5 h-5 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                                        </svg>
                                    ) : (
                                        <svg className="w-5 h-5 flex-shrink-0 animate-spin" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
                                        </svg>
                                    )}
                                    <span>{isFailed && status.error ? status.error : status.message}</span>
                                </div>
                            </div>
                        )}

                        {!isFailed && !isCompleted && (
                            <p className="text-center text-xs text-gray-400 dark:text-gray-500 font-medium">
                                Estimated time remaining: <span className="text-gray-600 dark:text-gray-300">~2-3 mins</span>
                            </p>
                        )}
                    </div>

                    <div className="flex gap-3 justify-center pt-4">
                        {isFailed ? (
                            <Button onClick={onRetry} variant="primary" className="px-8 py-3 shadow-lg shadow-blue-500/20 rounded-xl">
                                Try Again
                            </Button>
                        ) : !isCompleted && (
                            <Button onClick={onCancel} variant="secondary" outline className="px-8 py-3 text-gray-500 dark:text-gray-400 hover:text-red-500 dark:hover:text-red-400 border-gray-200 dark:border-gray-700 hover:bg-red-50 dark:hover:bg-red-900/10 rounded-xl transition-all">
                                Cancel Process
                            </Button>
                        )}
                    </div>
                </div>
            )}
        </Card>
    );
};

export default StatusTracker;
