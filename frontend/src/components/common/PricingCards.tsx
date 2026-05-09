import React from 'react';
import Card from '../Card';
import { Check } from 'lucide-react';

interface PricingCardsProps {
    selectedTier?: 'free' | 'pro';
    onSelect: (tier: 'free' | 'pro') => void;
    disabled?: boolean;
}

const PricingCards: React.FC<PricingCardsProps> = ({ selectedTier, onSelect, disabled = false }) => {
    return (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 max-w-4xl mx-auto">
            {/* Free Plan */}
            <div
                className={`relative flex flex-col transition-all duration-300 transform ${selectedTier === 'free' ? 'scale-105 z-10' : 'hover:-translate-y-1'}`}
            >
                <Card className={`h-full p-8 flex flex-col border-2 ${selectedTier === 'free'
                    ? 'border-[var(--accent-primary)] shadow-[0_0_30px_rgba(16,185,129,0.15)] bg-[var(--card-bg)]'
                    : 'border-transparent hover:border-[var(--border-color)] bg-[var(--bg-secondary)]'
                    }`}>
                    <div className="mb-6">
                        <h3 className="text-2xl font-bold text-[var(--text-primary)]">Free Tier</h3>
                        <div className="mt-4 flex items-baseline">
                            <span className="text-4xl font-black text-[var(--text-primary)]">$0</span>
                            <span className="ml-2 text-sm font-medium text-[var(--text-secondary)]">/month</span>
                        </div>
                        <p className="mt-2 text-sm text-[var(--text-secondary)]">Perfect for getting started</p>
                    </div>

                    <ul className="mb-8 space-y-4 flex-1">
                        <li className="flex items-start">
                            <div className="flex-shrink-0 p-1 bg-green-100 dark:bg-green-900/30 rounded-full mr-3">
                                <Check className="w-3.5 h-3.5 text-[var(--accent-primary)]" />
                            </div>
                            <span className="text-sm text-[var(--text-secondary)]">10 Video Conversions/mo</span>
                        </li>
                        <li className="flex items-start">
                            <div className="flex-shrink-0 p-1 bg-green-100 dark:bg-green-900/30 rounded-full mr-3">
                                <Check className="w-3.5 h-3.5 text-[var(--accent-primary)]" />
                            </div>
                            <span className="text-sm text-[var(--text-secondary)]">Standard Processing</span>
                        </li>
                        <li className="flex items-start">
                            <div className="flex-shrink-0 p-1 bg-green-100 dark:bg-green-900/30 rounded-full mr-3">
                                <Check className="w-3.5 h-3.5 text-[var(--accent-primary)]" />
                            </div>
                            <span className="text-sm text-[var(--text-secondary)]">720p Quality Export</span>
                        </li>
                    </ul>

                    <button
                        onClick={() => onSelect('free')}
                        disabled={disabled}
                        className={`w-full py-3 px-4 rounded-xl font-bold transition-all duration-200 ${selectedTier === 'free'
                            ? 'bg-[var(--bg-secondary)] text-[var(--text-primary)] border-2 border-[var(--text-primary)]'
                            : 'bg-[var(--bg-primary)] text-[var(--text-primary)] border border-[var(--border-color)] hover:border-[var(--accent-primary)] hover:text-[var(--accent-primary)]'
                            } ${disabled ? 'opacity-50 cursor-not-allowed' : ''}`}
                    >
                        {selectedTier === 'free' ? 'Selected' : 'Choose Free'}
                    </button>
                </Card>
            </div>

            {/* Pro Plan */}
            <div
                className={`relative flex flex-col transition-all duration-300 transform ${selectedTier === 'pro' ? 'scale-105 z-10' : 'hover:-translate-y-1'}`}
            >
                {/* Popular Badge */}
                <div className="absolute -top-4 left-1/2 transform -translate-x-1/2 z-20">
                    <span className="bg-gradient-to-r from-[var(--accent-primary)] to-[var(--accent-hover)] text-white text-xs font-bold px-4 py-1.5 rounded-full shadow-lg uppercase tracking-wider">
                        Most Popular
                    </span>
                </div>

                <Card className={`h-full p-8 flex flex-col border-2 ${selectedTier === 'pro'
                    ? 'border-[var(--accent-primary)] shadow-[0_0_40px_rgba(16,185,129,0.2)] bg-[var(--card-bg)]'
                    : 'border-transparent hover:border-[var(--border-color)] bg-[var(--bg-secondary)]'
                    }`}>
                    <div className="mb-6">
                        <h3 className="text-2xl font-bold text-[var(--text-primary)]">Pro Tier</h3>
                        <div className="mt-4 flex items-baseline">
                            <span className="text-4xl font-black text-[var(--text-primary)]">$19</span>
                            <span className="ml-2 text-sm font-medium text-[var(--text-secondary)]">/month</span>
                        </div>
                        <p className="mt-2 text-sm text-[var(--text-secondary)]">For serious content creators</p>
                    </div>

                    <ul className="mb-8 space-y-4 flex-1">
                        <li className="flex items-start">
                            <div className="flex-shrink-0 p-1 bg-[var(--accent-primary)] rounded-full mr-3">
                                <Check className="w-3.5 h-3.5 text-white" />
                            </div>
                            <span className="text-sm font-medium text-[var(--text-primary)]">100 Video Conversions/mo</span>
                        </li>
                        <li className="flex items-start">
                            <div className="flex-shrink-0 p-1 bg-[var(--accent-primary)] rounded-full mr-3">
                                <Check className="w-3.5 h-3.5 text-white" />
                            </div>
                            <span className="text-sm font-medium text-[var(--text-primary)]">Priority Processing</span>
                        </li>
                        <li className="flex items-start">
                            <div className="flex-shrink-0 p-1 bg-[var(--accent-primary)] rounded-full mr-3">
                                <Check className="w-3.5 h-3.5 text-white" />
                            </div>
                            <span className="text-sm font-medium text-[var(--text-primary)]">4K Quality Support</span>
                        </li>
                        <li className="flex items-start">
                            <div className="flex-shrink-0 p-1 bg-[var(--accent-primary)] rounded-full mr-3">
                                <Check className="w-3.5 h-3.5 text-white" />
                            </div>
                            <span className="text-sm font-medium text-[var(--text-primary)]">Early Access Features</span>
                        </li>
                    </ul>

                    <button
                        onClick={() => onSelect('pro')}
                        disabled={true}
                        className={`w-full py-3 px-4 rounded-xl font-bold shadow-lg transition-all duration-200 transform hover:translate-y-px ${selectedTier === 'pro'
                            ? 'bg-[var(--accent-primary)] text-white hover:bg-[var(--accent-hover)]'
                            : 'bg-[var(--text-primary)] text-[var(--bg-primary)] hover:bg-[var(--text-secondary)]'
                            } opacity-50 cursor-not-allowed`}
                    >
                        {selectedTier === 'pro' ? 'Selected' : 'Upgrade to Pro'}
                    </button>
                </Card>
            </div>
        </div>
    );
};

export default PricingCards;
