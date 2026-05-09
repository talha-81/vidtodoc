import { useEffect, useState } from 'react';

const SuccessAnimation = () => {
    const [isVisible, setIsVisible] = useState(false);

    useEffect(() => {
        setIsVisible(true);
    }, []);

    return (
        <div className={`flex flex-col items-center justify-center py-12 transition-all duration-1000 transform ${isVisible ? 'scale-100 opacity-100' : 'scale-50 opacity-0'}`}>
            <div className="relative">
                {/* Outer Circle Pulse */}
                <div className="absolute inset-0 rounded-full bg-green-100 dark:bg-green-900/20 animate-ping opacity-25" />

                {/* Main Checkmark Container */}
                <div className="relative bg-green-100 dark:bg-green-900/30 p-6 rounded-full shadow-lg border-2 border-green-500 dark:border-green-600">
                    <svg className="w-20 h-20 text-green-600 dark:text-green-400 checkmark" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            strokeWidth="3"
                            d="M5 13l4 4L19 7"
                            className="path"
                        />
                    </svg>
                </div>

                {/* Particle Elements (Simplified confetti) */}
                {[...Array(6)].map((_, i) => (
                    <div
                        key={i}
                        className="absolute w-2 h-2 rounded-full bg-green-500 animate-bounce"
                        style={{
                            top: '50%',
                            left: '50%',
                            marginTop: '-4px',
                            marginLeft: '-4px',
                            transform: `rotate(${i * 60}deg) translateY(-60px)`,
                            animationDelay: `${i * 0.1}s`,
                        }}
                    />
                ))}
            </div>

            <div className="mt-8 text-center space-y-2 fade-in">
                <h2 className="text-3xl font-extrabold text-gray-900 dark:text-white tracking-tight">
                    Tutorial Ready!
                </h2>
                <p className="text-gray-500 dark:text-gray-400 max-w-xs mx-auto text-lg">
                    We've successfully converted your video into a high-quality guide.
                </p>
            </div>

            <style>{`
                .checkmark .path {
                    stroke-dasharray: 100;
                    stroke-dashoffset: 100;
                    animation: dash 0.8s ease-in-out forwards 0.2s;
                }

                @keyframes dash {
                    to {
                        stroke-dashoffset: 0;
                    }
                }
            `}</style>
        </div>
    );
};

export default SuccessAnimation;
