
import React, { useState, useRef, useEffect } from 'react';
import { ChevronDown, Check } from 'lucide-react';

export interface SelectOption {
    label: string;
    value: string;
    icon?: React.ElementType; // Optional icon for the option
}

interface SelectProps {
    label?: string;
    value: string;
    onChange: (value: string) => void;
    options: SelectOption[];
    placeholder?: string;
    className?: string;
    disabled?: boolean;
    description?: string;
}

const Select: React.FC<SelectProps> = ({
    label,
    value,
    onChange,
    options,
    placeholder = 'Select an option',
    className = '',
    disabled = false,
    description
}) => {
    const [isOpen, setIsOpen] = useState(false);
    const [searchTerm, setSearchTerm] = useState('');
    const containerRef = useRef<HTMLDivElement>(null);

    const filteredOptions = options.filter(opt =>
        opt.label.toLowerCase().includes(searchTerm.toLowerCase())
    );


    const selectedOption = options.find(opt => opt.value === value);

    const toggleOpen = () => {
        if (!disabled) {
            if (!isOpen) setSearchTerm('');
            setIsOpen(!isOpen);
        }
    };

    // Close dropdown when clicking outside
    useEffect(() => {
        const handleClickOutside = (event: MouseEvent) => {
            if (containerRef.current && !containerRef.current.contains(event.target as Node)) {
                setIsOpen(false);
            }
        };

        document.addEventListener('mousedown', handleClickOutside);
        return () => document.removeEventListener('mousedown', handleClickOutside);
    }, []);

    const handleSelect = (optionValue: string) => {
        if (disabled) return;
        onChange(optionValue);
        setIsOpen(false);
    };

    return (
        <div className={`w-full ${className}`} ref={containerRef}>
            {label && (
                <label className="block text-sm font-semibold text-[var(--text-secondary)] mb-2 ml-1">
                    {label}
                </label>
            )}

            <div className="relative">
                <button
                    type="button"
                    onClick={toggleOpen}
                    disabled={disabled}
                    className={`
                        w-full flex items-center justify-between px-4 py-3.5 
                        bg-[var(--bg-secondary)] border rounded-xl outline-none transition-all duration-200
                        text-left font-medium
                        ${isOpen
                            ? 'border-[var(--accent-primary)] ring-2 ring-[var(--accent-primary)]/20 shadow-lg shadow-[var(--accent-primary)]/5'
                            : 'border-[var(--border-color)] hover:border-[var(--text-secondary)]'
                        }
                        ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}
                    `}
                >
                    <span className={`block truncate ${!selectedOption ? 'text-[var(--text-secondary)]' : 'text-[var(--text-primary)]'}`}>
                        {selectedOption ? selectedOption.label : placeholder}
                    </span>
                    <ChevronDown
                        size={18}
                        className={`
                            text-[var(--text-secondary)] transition-transform duration-300
                            ${isOpen ? 'transform rotate-180 text-[var(--accent-primary)]' : ''}
                        `}
                    />
                </button>

                {/* Dropdown Menu */}
                {isOpen && (
                    <div className="
                        absolute z-50 w-full mt-2 
                        bg-[var(--bg-card)] border border-[var(--border-color)] rounded-xl 
                        shadow-xl shadow-black/5 dark:shadow-black/20 
                        overflow-hidden animate-in fade-in slide-in-from-top-2 duration-200
                    ">
                        {/* Search Input */}
                        <div className="p-2 border-b border-[var(--border-color)]">
                            <input
                                type="text"
                                className="w-full px-3 py-2 bg-[var(--bg-secondary)] border border-[var(--border-color)] rounded-lg text-sm text-[var(--text-primary)] focus:outline-none focus:ring-2 focus:ring-[var(--accent-primary)]/50"
                                placeholder="Search..."
                                value={searchTerm}
                                onChange={(e) => setSearchTerm(e.target.value)}
                                onClick={(e) => e.stopPropagation()}
                            />
                        </div>

                        <div className="max-h-60 overflow-y-auto custom-scrollbar p-1.5 space-y-0.5">
                            {filteredOptions.length > 0 ? (
                                filteredOptions.map((option) => {
                                    const isSelected = option.value === value;
                                    const Icon = option.icon;

                                    return (
                                        <button
                                            key={option.value}
                                            type="button"
                                            onClick={() => handleSelect(option.value)}
                                            className={`
                                                w-full flex items-center justify-between px-3 py-2.5 rounded-lg text-sm transition-all duration-150
                                                ${isSelected
                                                    ? 'bg-[var(--accent-primary)] text-white font-medium shadow-md shadow-[var(--accent-primary)]/20'
                                                    : 'text-[var(--text-primary)] hover:bg-[var(--bg-secondary)] dark:hover:bg-gray-800'
                                                }
                                            `}
                                        >
                                            <div className="flex items-center gap-2.5 truncate">
                                                {Icon && <Icon size={16} className={isSelected ? 'text-white' : 'text-[var(--text-secondary)]'} />}
                                                <span className="truncate">{option.label}</span>
                                            </div>
                                            {isSelected && <Check size={16} className="flex-shrink-0" />}
                                        </button>
                                    );
                                })
                            ) : (
                                <div className="px-3 py-2.5 text-sm text-[var(--text-secondary)] text-center">
                                    No options found
                                </div>
                            )}
                        </div>
                    </div>
                )}
            </div>

            {description && (
                <p className="mt-1.5 ml-1 text-xs text-gray-500 dark:text-gray-400">
                    {description}
                </p>
            )}
        </div>
    );
};

export default Select;
