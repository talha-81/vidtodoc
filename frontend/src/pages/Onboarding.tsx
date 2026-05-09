import { ChevronLeft, CheckCircle2 } from 'lucide-react';
import Button from '../components/Button';
import Slide, { type Option } from '../components/Onboarding/Slide';
import { useOnboarding } from '../hooks/useOnboarding';
import { useAuth } from '../hooks/useAuth';

const USE_CASE_OPTIONS: Option[] = [
    { value: 'Tutorial Creation', emoji: '📚' },
    { value: 'Documentation', emoji: '📝' },
    { value: 'Training Materials', emoji: '🎓' },
    { value: 'Product Demos', emoji: '🎬' },
    { value: 'Other', emoji: '💡' },
];

const VIDEO_TYPE_OPTIONS: Option[] = [
    { value: 'Educational Content', emoji: '👨‍🏫' },
    { value: 'Product Demos', emoji: '🛍️' },
    { value: 'Webinars/Presentations', emoji: '🎤' },
    { value: 'Screen Recordings', emoji: '🖥️' },
    { value: 'Other', emoji: '📹' },
];

const ROLE_OPTIONS: Option[] = [
    { value: 'Teacher/Educator', emoji: '👩‍🏫' },
    { value: 'Developer', emoji: '👨‍💻' },
    { value: 'Content Creator', emoji: '🎨' },
    { value: 'Product Manager', emoji: '📊' },
    { value: 'Marketing Professional', emoji: '📈' },
    { value: 'Other', emoji: '💼' },
];

const Onboarding = () => {
    const {
        currentSlide,
        formData,
        loading,
        canProceed,
        nextSlide,
        prevSlide,
        handleComplete,
        updateField,
        handleVideoTypeToggle,
        authLoading
    } = useOnboarding();

    const { isAuthenticated, user } = useAuth();

    if (authLoading) {
        return (
            <div className="min-h-screen flex items-center justify-center bg-gray-50 dark:bg-gray-950">
                <div className="flex flex-col items-center gap-4">
                    <div className="w-12 h-12 border-4 border-blue-600 border-t-transparent rounded-full animate-spin" />
                    <p className="text-gray-500 font-bold uppercase tracking-widest text-[10px]">Initializing Setup...</p>
                </div>
            </div>
        );
    }

    // Additional check: if user is authenticated and has completed onboarding, show redirect message
    // This is a backup in case the hook's redirect hasn't triggered yet
    if (!authLoading && isAuthenticated && user?.onboarding_completed) {
        return (
            <div className="min-h-screen flex items-center justify-center bg-gray-50 dark:bg-gray-950">
                <div className="flex flex-col items-center gap-4">
                    <div className="w-16 h-16 bg-green-50 dark:bg-green-900/20 rounded-full flex items-center justify-center mb-4">
                        <svg className="w-8 h-8 text-green-600 dark:text-green-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                        </svg>
                    </div>
                    <h2 className="text-2xl font-bold text-gray-900 dark:text-white">You have already completed onboarding!</h2>
                    <p className="text-gray-500 dark:text-gray-400">Redirecting to dashboard...</p>
                    <div className="w-12 h-12 border-4 border-blue-600 border-t-transparent rounded-full animate-spin mt-4" />
                </div>
            </div>
        );
    }

    return (
        <div className="min-h-screen flex w-full font-sans bg-[var(--bg-primary)] items-center justify-center p-4 transition-colors duration-300">
            <div className="w-full max-w-4xl bg-[var(--bg-secondary)] rounded-[1.5rem] shadow-xl shadow-[var(--shadow-color)] border border-[var(--border-color)] overflow-hidden flex flex-col h-[650px] transition-all duration-300">

                {/* Minimal Header */}
                <div className="px-8 py-6 flex justify-center items-center bg-[var(--bg-secondary)] z-20 border-b border-[var(--border-color)]">
                    <span className="font-black text-2xl tracking-tighter text-[var(--text-primary)] uppercase">Vid2Doc</span>
                </div>

                {/* Slides Container - Main Question Space */}
                <div className="relative flex-1 overflow-hidden bg-[var(--bg-secondary)]">
                    <Slide
                        title="Question 1"
                        description="What brings you to Vid2Doc?"
                        options={USE_CASE_OPTIONS}
                        selectedValue={formData.primaryUseCase}
                        onSelect={(val) => updateField('primaryUseCase', val)}
                        isActive={currentSlide === 0}
                        isPrev={currentSlide > 0}
                    />

                    <Slide
                        title="Question 2"
                        description="Select the types of videos you'll convert"
                        options={VIDEO_TYPE_OPTIONS}
                        selectedValue={formData.videoTypes}
                        onSelect={handleVideoTypeToggle}
                        isActive={currentSlide === 1}
                        isPrev={currentSlide > 1}
                        isMulti
                    />

                    <Slide
                        title="Question 3"
                        description="Tell us about your role"
                        options={ROLE_OPTIONS}
                        selectedValue={formData.userRole}
                        onSelect={(val) => updateField('userRole', val)}
                        isActive={currentSlide === 2}
                        isPrev={currentSlide > 2}
                    />
                </div>

                {/* Navigation Footer - Bottom Centered Strategy */}
                <div className="px-8 py-8 flex flex-col items-center gap-6 bg-[var(--bg-secondary)] z-20 border-t border-[var(--border-color)]">

                    {/* Centered Navigation Buttons */}
                    <div className="flex items-center gap-4">
                        <button
                            type="button"
                            onClick={prevSlide}
                            disabled={currentSlide === 0}
                            className={`w-12 h-12 flex items-center justify-center rounded-xl border border-[var(--border-color)] text-[var(--text-secondary)] hover:text-blue-600 hover:border-blue-100 dark:hover:border-blue-900 transition-all ${currentSlide === 0 ? 'opacity-0 pointer-events-none' : 'opacity-100'
                                }`}
                        >
                            <ChevronLeft className="w-5 h-5" />
                        </button>

                        {currentSlide < 2 ? (
                            <Button
                                type="button"
                                onClick={nextSlide}
                                disabled={!canProceed()}
                                variant="primary"
                                className="w-48 h-12 bg-blue-600 hover:bg-blue-700 text-white shadow-lg shadow-blue-500/20 text-sm font-bold rounded-xl transition-all hover:scale-[1.02] active:scale-95 disabled:scale-100"
                            >
                                Next Step
                            </Button>
                        ) : (
                            <Button
                                type="button"
                                onClick={() => handleComplete()}
                                disabled={!canProceed()}
                                loading={loading}
                                variant="primary"
                                className="w-56 h-12 bg-blue-600 hover:bg-blue-700 text-white shadow-lg shadow-blue-500/20 text-sm font-bold rounded-xl transition-all hover:scale-[1.02] active:scale-95 disabled:scale-100"
                            >
                                Finish Setup
                                {!loading && <CheckCircle2 className="w-4 h-4 ml-2" />}
                            </Button>
                        )}
                    </div>

                    {/* Progress Bar Section */}
                    <div className="w-72 flex flex-col gap-3">
                        <div className="h-1.5 w-full bg-gray-100 dark:bg-gray-800 rounded-full overflow-hidden">
                            <div
                                className="h-full bg-blue-600 transition-all duration-700 ease-in-out rounded-full"
                                style={{ width: `${((currentSlide + 1) / 3) * 100}%` }}
                            />
                        </div>

                        <div className="flex justify-between items-center px-1">
                            <span className="text-[9px] font-bold uppercase tracking-widest text-[var(--text-secondary)]">
                                Step {currentSlide + 1} of 3
                            </span>
                            <span className="text-[9px] font-bold uppercase tracking-widest text-[var(--text-secondary)]">
                                {Math.round(((currentSlide + 1) / 3) * 100)}%
                            </span>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Onboarding;
