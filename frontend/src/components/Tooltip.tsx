import { useState, type ReactNode } from 'react';
import { HelpCircle } from 'lucide-react';

interface TooltipProps {
    content: string;
    children?: ReactNode;
    placement?: 'top' | 'right' | 'bottom' | 'left';
    className?: string;
}

const Tooltip = ({ content, children, placement = 'top', className = '' }: TooltipProps) => {
    const [isVisible, setIsVisible] = useState(false);

    // Position classes based on placement
    const positionClasses = {
        top: 'bottom-full left-1/2 -translate-x-1/2 mb-2',
        right: 'left-full top-1/2 -translate-y-1/2 ml-2',
        bottom: 'top-full left-1/2 -translate-x-1/2 mt-2',
        left: 'right-full top-1/2 -translate-y-1/2 mr-2',
    };

    return (
        <div
            className={`relative inline-block ${className}`}
            onMouseEnter={() => setIsVisible(true)}
            onMouseLeave={() => setIsVisible(false)}
            onFocus={() => setIsVisible(true)}
            onBlur={() => setIsVisible(false)}
        >
            {/* Trigger Element */}
            {children || (
                <button
                    type="button"
                    className="text-[var(--text-secondary)] hover:text-[var(--accent-primary)] transition-colors focus:outline-none"
                    aria-label="More information"
                >
                    <HelpCircle size={16} />
                </button>
            )}

            {/* Tooltip Content */}
            {isVisible && (
                <div className={`absolute z-50 w-64 p-3 text-xs text-white bg-gray-900 rounded-lg shadow-lg ${positionClasses[placement]} animate-in fade-in zoom-in-95 duration-200`}>
                    {content}
                    {/* Arrow */}
                    <div className={`absolute w-2 h-2 bg-gray-900 transform rotate-45 
                        ${placement === 'top' ? 'bottom-[-4px] left-1/2 -translate-x-1/2' : ''}
                        ${placement === 'bottom' ? 'top-[-4px] left-1/2 -translate-x-1/2' : ''}
                        ${placement === 'left' ? 'right-[-4px] top-1/2 -translate-y-1/2' : ''}
                        ${placement === 'right' ? 'left-[-4px] top-1/2 -translate-y-1/2' : ''}
                    `}></div>
                </div>
            )}
        </div>
    );
};

export default Tooltip;
