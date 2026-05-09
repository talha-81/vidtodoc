import type { InputProps } from '../types';

/**
 * Reusable Input component with label, error handling, and styling.
 * 
 * @param {InputProps} props - The properties for the input.
 * @param {string} [props.label] - The label text for the input.
 * @param {string} [props.type='text'] - The HTML input type.
 * @param {string} [props.value] - The current value of the input.
 * @param {string} [props.defaultValue] - The default value for uncontrolled usage.
 * @param {function} [props.onChange] - Callback fired when value changes.
 * @param {string} [props.placeholder] - Placeholder text.
 * @param {string} [props.error] - Error message to display.
 * @param {boolean} [props.disabled=false] - Whether the input is disabled.
 * @param {boolean} [props.required=false] - Whether the input is required.
 * @param {string} [props.className=''] - Additional CSS classes.
 * 
 * @returns {JSX.Element} The rendered Input component.
 */
const Input = ({
    label,
    type = 'text',
    value,
    defaultValue,
    onChange,
    placeholder,
    error,
    disabled = false,
    required = false,
    className = '',
    icon: Icon,
    iconClass = 'text-[var(--text-secondary)]',
    rightElement,
    'data-testid': testId,
    ...rest
}: InputProps & Omit<React.InputHTMLAttributes<HTMLInputElement>, 'onChange'> & { icon?: React.ElementType; iconClass?: string; rightElement?: React.ReactNode }) => {
    return (
        <div className={`w-full ${className}`}>
            {label && (
                <label className="block text-sm font-semibold text-[var(--text-secondary)] mb-2 ml-1">
                    {label}
                    {required && <span className="text-red-500 ml-1">*</span>}
                </label>
            )}
            <div className="relative group">
                {Icon && (
                    <div className={`absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none transition-colors duration-200 group-focus-within:text-[var(--accent-primary)] ${iconClass}`}>
                        <Icon size={20} strokeWidth={2} />
                    </div>
                )}
                <input
                    type={type}
                    value={value}
                    defaultValue={defaultValue}
                    onChange={(e) => onChange?.(e.target.value)}
                    placeholder={placeholder}
                    disabled={disabled}
                    required={required}
                    data-testid={testId}
                    className={`w-full ${Icon ? 'pl-11' : 'pl-4'} ${rightElement ? 'pr-12' : 'pr-4'} py-3.5 bg-[var(--bg-secondary)] border rounded-xl outline-none transition-all duration-200
                        text-[var(--text-primary)] placeholder-[var(--text-secondary)] font-medium
                        border-[var(--border-color)] hover:border-[var(--text-secondary)]
                        focus:ring-2 focus:ring-[var(--accent-primary)]/20 focus:border-[var(--accent-primary)]
                        disabled:opacity-50 disabled:cursor-not-allowed
                        ${error ? 'border-red-500 ring-4 ring-red-500/10 focus:border-red-500 focus:ring-red-500/20' : ''}
                    `}
                    {...rest}
                />
                {rightElement && (
                    <div className="absolute inset-y-0 right-0 pr-4 flex items-center">
                        {rightElement}
                    </div>
                )}
            </div>
            {error && (
                <div className="mt-1.5 ml-1 flex items-center text-sm text-red-500 animate-fadeIn">
                    <svg className="w-4 h-4 mr-1.5 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                    </svg>
                    {error}
                </div>
            )}
        </div>
    );
};

export default Input;
