
export interface Option {
    value: string;
    emoji: string;
}

interface SlideProps {
    title: string;
    description: string;
    options: Option[];
    selectedValue: string | string[];
    onSelect: (value: string) => void;
    isActive: boolean;
    isPrev: boolean;
    isMulti?: boolean;
}

const Slide = ({
    title,
    description,
    options,
    selectedValue,
    onSelect,
    isActive,
    isPrev,
    isMulti = false,
}: SlideProps) => {

    // Smooth fade/slide transition
    const transitionStyles = isActive
        ? 'opacity-100 translate-y-0'
        : isPrev
            ? 'opacity-0 -translate-y-4 pointer-events-none'
            : 'opacity-0 translate-y-4 pointer-events-none';

    const isSelected = (value: string) => {
        if (Array.isArray(selectedValue)) {
            return selectedValue.includes(value);
        }
        return selectedValue === value;
    };

    return (
        <div
            className={`absolute inset-0 transition-all duration-700 ease-out p-6 md:p-8 flex flex-col items-center bg-[var(--bg-secondary)] ${transitionStyles}`}
        >
            {/* Centered Heading section */}
            <div className="text-center mb-8 w-full max-w-2xl">
                <h2 className="text-3xl font-extrabold text-[var(--text-primary)] mb-2 tracking-tight">
                    {title}
                </h2>
                <p className="text-[var(--text-secondary)] text-base font-medium">
                    {description}
                </p>
            </div>

            {/* List-style Grid */}
            <div className="w-full max-w-2xl mx-auto flex flex-col gap-3 overflow-y-auto pr-1 custom-scrollbar">
                {options.map((option) => {
                    const selected = isSelected(option.value);

                    return (
                        <button
                            key={option.value}
                            type="button"
                            onClick={() => onSelect(option.value)}
                            className={`group relative flex items-center p-4 rounded-xl transition-all duration-200 border-2 outline-none
                                ${selected
                                    ? 'bg-blue-50/50 dark:bg-blue-900/10 border-blue-600 shadow-sm'
                                    : 'bg-[var(--bg-primary)] border-[var(--border-color)] hover:border-blue-200 dark:hover:border-blue-800 hover:bg-gray-50 dark:hover:bg-gray-800'
                                }`}
                        >
                            {/* Minimalism: Small Emoji or Status Indicator */}
                            <div className={`mr-4 text-xl transition-all duration-300 ${selected ? 'scale-110' : 'grayscale opacity-60'}`}>
                                {option.emoji}
                            </div>

                            {/* Option Label */}
                            <span className={`flex-1 text-left font-bold text-sm transition-colors duration-200 ${selected ? 'text-blue-600 dark:text-blue-400' : 'text-[var(--text-secondary)] group-hover:text-blue-600 dark:group-hover:text-blue-400'
                                }`}>
                                {option.value}
                            </span>

                            {/* UI Component: Checkbox or Radio Circle */}
                            {isMulti ? (
                                <div className={`w-5 h-5 rounded-md border-2 flex items-center justify-center transition-all ${selected
                                    ? 'bg-blue-600 border-blue-600 scale-105'
                                    : 'border-[var(--border-color)] bg-[var(--bg-primary)]'
                                    }`}>
                                    {selected && (
                                        <svg className="w-3 h-3 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={4}>
                                            <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
                                        </svg>
                                    )}
                                </div>
                            ) : (
                                <div className={`w-5 h-5 rounded-full border-2 flex items-center justify-center transition-all ${selected
                                    ? 'border-blue-600'
                                    : 'border-[var(--border-color)] bg-[var(--bg-primary)]'
                                    }`}>
                                    {selected && (
                                        <div className="w-2.5 h-2.5 rounded-full bg-blue-600 animate-in zoom-in-50 duration-200" />
                                    )}
                                </div>
                            )}
                        </button>
                    );
                })}
            </div>
        </div>
    );
};

export default Slide;
