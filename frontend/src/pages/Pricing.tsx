import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import PricingCards from '../components/common/PricingCards';
import Button from '../components/Button';
import { useAuth } from '../hooks/useAuth'; // Import useAuth
import { userService } from '../services/user'; // Import userService

const Pricing = () => {
    const navigate = useNavigate();
    const { isAuthenticated, refetchUser } = useAuth(); // Get auth state
    const [loading, setLoading] = useState(false);

    const handleSelectPlan = async (tier: 'free' | 'pro') => {
        if (isAuthenticated) {
            try {
                setLoading(true);
                // In a real app, this would redirect to Stripe/Payment gateway
                // For now, we directly upgrade the user
                await userService.upgradeTier(tier);
                // Refresh user profile to reflect changes
                if (refetchUser) {
                    await refetchUser();
                }
                navigate('/dashboard');
            } catch (error) {
                console.error('Upgrade failed:', error);
                // Ideally show an error notification here
            } finally {
                setLoading(false);
            }
        } else {
            navigate(`/register?tier=${tier}`);
        }
    };

    return (
        <div className="bg-[var(--bg-primary)] min-h-[calc(100vh-4rem)] py-20 px-4 sm:px-6 lg:px-8 transition-colors duration-300">
            <div className="max-w-7xl mx-auto space-y-12">
                <div className="text-center">
                    <h1 className="text-4xl font-black text-[var(--text-primary)] sm:text-5xl md:text-6xl tracking-tight">
                        Simple, Transparent Pricing
                    </h1>
                    <p className="mt-4 max-w-2xl mx-auto text-xl text-[var(--text-secondary)]">
                        Choose the plan that best fits your content creation needs. No hidden fees.
                    </p>
                </div>

                <div className="mt-16 max-w-4xl mx-auto">
                    <PricingCards
                        onSelect={handleSelectPlan}
                        disabled={loading}
                    />
                </div>

                <div className="mt-16 flex justify-center">
                    <div className="bg-[var(--bg-secondary)] px-8 py-4 rounded-2xl flex items-center space-x-3 shadow-sm border border-[var(--border-color)]">
                        <span className="text-[var(--text-secondary)] font-medium">Already have an account?</span>
                        <Button
                            variant="secondary"
                            onClick={() => navigate('/login')}
                            className="font-bold text-blue-600 hover:text-blue-700 hover:bg-blue-50 dark:hover:bg-blue-900/20 border-none"
                        >
                            Log in
                        </Button>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Pricing;
