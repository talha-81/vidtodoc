import type { JobStatus } from '../types/job';

interface Milestone {
    id: JobStatus;
    label: string;
    description: string;
    icon: (props: { className?: string }) => React.JSX.Element;
}

const MILESTONES: Milestone[] = [
    {
        id: 'downloading',
        label: 'Download',
        description: 'Fetching video content',
        icon: (props) => (
            <svg {...props} fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M9 19l3 3m0 0l3-3m-3 3V10" />
            </svg>
        ),
    },
    {
        id: 'transcribing',
        label: 'Transcribe',
        description: 'Generating text from audio',
        icon: (props) => (
            <svg {...props} fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z" />
            </svg>
        ),
    },
    {
        id: 'structuring',
        label: 'Structure',
        description: 'Organizing into steps',
        icon: (props) => (
            <svg {...props} fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 6h16M4 12h16m-7 6h7" />
            </svg>
        ),
    },
    {
        id: 'generating',
        label: 'Finalize',
        description: 'Extracting frames & PDF',
        icon: (props) => (
            <svg {...props} fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
        ),
    },
];

interface ProgressMilestonesProps {
    currentStatus: JobStatus;
}

const ProgressMilestones = ({ currentStatus }: ProgressMilestonesProps) => {
    const getStatusIndex = (status: JobStatus) => {
        if (status === 'completed') return 4;
        if (status === 'pending') return 0;
        if (status === 'downloading') return 0;
        if (status === 'transcribing') return 1;
        if (status === 'structuring') return 2;
        if (status === 'generating') return 3;
        return 0;
    };

    const currentIndex = getStatusIndex(currentStatus);

    return (
        <div className="py-8">
            <div className="relative">
                {/* Connector Line */}
                <div className="absolute top-5 left-0 w-full h-0.5 bg-gray-200 dark:bg-gray-700 -z-10" />
                <div
                    className="absolute top-5 left-0 h-0.5 bg-blue-600 transition-all duration-1000 ease-in-out -z-10"
                    style={{ width: `${(currentIndex / 3) * 100}%` }}
                />

                <div className="flex justify-between">
                    {MILESTONES.map((milestone, index) => {
                        const isCompleted = index < currentIndex || currentStatus === 'completed';
                        const isActive = index === currentIndex && currentStatus !== 'completed';

                        return (
                            <div key={milestone.id} className="flex flex-col items-center">
                                <div
                                    className={`w-10 h-10 rounded-full flex items-center justify-center transition-all duration-500 ${isCompleted ? 'bg-blue-600 text-white shadow-lg' :
                                        isActive ? 'bg-white dark:bg-gray-800 border-2 border-blue-600 text-blue-600 animate-pulse shadow-glow dark:shadow-blue-900/20' :
                                            'bg-white dark:bg-gray-800 border-2 border-gray-200 dark:border-gray-700 text-gray-400 dark:text-gray-500'
                                        }`}
                                >
                                    {isCompleted ? (
                                        <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="3" d="M5 13l4 4L19 7" />
                                        </svg>
                                    ) : (
                                        <milestone.icon className="w-5 h-5" />
                                    )}
                                </div>
                                <div className="mt-3 text-center">
                                    <p className={`text-xs font-bold uppercase tracking-wider ${isCompleted ? 'text-blue-600' :
                                        isActive ? 'text-blue-900 dark:text-blue-400' :
                                            'text-gray-400 dark:text-gray-500'
                                        }`}>
                                        {milestone.label}
                                    </p>
                                    <p className="text-[10px] text-gray-500 dark:text-gray-400 mt-1 max-w-[80px] leading-tight">
                                        {milestone.description}
                                    </p>
                                </div>
                            </div>
                        );
                    })}
                </div>
            </div>
        </div>
    );
};

export default ProgressMilestones;
