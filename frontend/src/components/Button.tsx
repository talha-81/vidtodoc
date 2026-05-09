import type { ButtonProps } from '../types';

/**
 * Reusable Button component with multiple variants, sizes, and states.
 * 
 * @param {ButtonProps} props - The properties for the button.
 * @param {React.ReactNode} props.children - The content to display inside the button.
 * @param {string} [props.variant='primary'] - The visual style variant (primary, secondary, danger, outline).
 * @param {string} [props.size='md'] - The size of the button (sm, md, lg).
 * @param {boolean} [props.loading=false] - Whether the button is in a loading state.
 * @param {boolean} [props.disabled=false] - Whether the button is disabled.
 * @param {boolean} [props.outline=false] - Whether to use an outline style for the variant.
 * @param {function} [props.onClick] - Click event handler.
 * @param {string} [props.type='button'] - The HTML button type.
 * @param {string} [props.className=''] - Additional CSS classes.
 * 
 * @returns {JSX.Element} The rendered button element.
 */
const Button = ({
    children,
    variant = 'primary',
    size = 'md',
    loading = false,
    disabled = false,
    outline = false,
    onClick,
    type = 'button',
    className = '',
    ...props
}: ButtonProps) => {
    const baseStyles = 'font-medium rounded-lg transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-offset-2 flex items-center justify-center';

    const variants = {
        primary: outline ? 'border-2 border-[var(--accent-primary)] text-[var(--accent-primary)] hover:bg-[var(--accent-primary)]/10 focus:ring-[var(--accent-primary)]' : 'bg-[var(--accent-primary)] text-white hover:bg-[var(--accent-hover)] focus:ring-[var(--accent-primary)] shadow-md hover:shadow-emerald-500/20 disabled:bg-slate-400',
        secondary: outline ? 'border-2 border-slate-300 dark:border-slate-600 text-slate-600 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800 focus:ring-slate-500' : 'bg-slate-200 dark:bg-slate-700 text-slate-800 dark:text-slate-100 hover:bg-slate-300 dark:hover:bg-slate-600 focus:ring-slate-500 disabled:bg-slate-100 dark:disabled:bg-slate-800',
        danger: outline ? 'border-2 border-red-600 text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-900/30 focus:ring-red-500' : 'bg-red-600 text-white hover:bg-red-700 focus:ring-red-500 disabled:bg-red-300 dark:disabled:bg-red-800',
        outline: 'border-2 border-slate-300 dark:border-slate-600 text-slate-600 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800 focus:ring-slate-500',
    };

    const sizeStyles = {
        sm: 'px-3 py-1.5 text-sm',
        md: 'px-4 py-2 text-base',
        lg: 'px-6 py-3 text-lg',
    };

    return (
        <button
            type={type}
            onClick={onClick}
            disabled={disabled || loading}
            className={`${baseStyles} ${variants[variant]} ${sizeStyles[size]} ${className} ${disabled || loading ? 'cursor-not-allowed opacity-60' : 'cursor-pointer'
                }`}
            {...props}
        >
            {loading ? (
                <span className="flex items-center gap-2">
                    <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
                        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                        <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                    </svg>
                    Loading...
                </span>
            ) : (
                children
            )}
        </button>
    );
};

export default Button;
