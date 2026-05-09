import Button from './Button';

interface HistoryEmptyStateProps {
    onAction: () => void;
}

const HistoryEmptyState = ({ onAction }: HistoryEmptyStateProps) => {
    return (
        <div className="flex flex-col items-center justify-center py-20 px-4 text-center bg-[var(--bg-secondary)] rounded-2xl border-2 border-dashed border-[var(--border-color)] transition-all duration-300">
            <div className="bg-[var(--accent-primary)]/10 p-6 rounded-full mb-6">
                <svg className="w-12 h-12 text-[var(--accent-primary)]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
                </svg>
            </div>

            <h3 className="text-2xl font-black text-[var(--text-primary)] mb-2">
                No tutorials yet
            </h3>
            <p className="text-[var(--text-secondary)] max-w-sm mb-10 leading-relaxed">
                Convert your favorite educational videos into beautiful, readable tutorials. Just paste a link to get started!
            </p>

            <Button
                variant="primary"
                className="px-10 h-14 text-lg shadow-xl shadow-emerald-500/20 transform hover:-translate-y-1 transition-all font-black"
                onClick={onAction}
            >
                Start First Conversion
            </Button>

            <div className="mt-12 flex flex-wrap justify-center gap-8 items-center text-xs text-[var(--text-secondary)] font-black uppercase tracking-widest">
                <span className="flex items-center gap-2">
                    <svg className="w-4 h-4 text-[var(--accent-primary)]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M5 13l4 4L19 7" />
                    </svg>
                    High Quality PDF
                </span>
                <span className="flex items-center gap-2">
                    <svg className="w-4 h-4 text-[var(--accent-primary)]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M5 13l4 4L19 7" />
                    </svg>
                    AI Transcription
                </span>
                <span className="flex items-center gap-2">
                    <svg className="w-4 h-4 text-[var(--accent-primary)]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M5 13l4 4L19 7" />
                    </svg>
                    Custom Layouts
                </span>
            </div>
        </div>
    );
};

export default HistoryEmptyState;
