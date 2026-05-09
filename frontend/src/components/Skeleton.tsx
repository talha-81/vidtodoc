import { memo } from 'react';

interface SkeletonProps {
    className?: string;
    variant?: 'text' | 'rect' | 'circle';
}

const Skeleton = memo(({ className = '', variant = 'rect' }: SkeletonProps) => {
    const baseClasses = 'bg-gray-200 dark:bg-gray-800 animate-pulse';
    const variantClasses = {
        text: 'h-4 w-full rounded',
        rect: 'rounded-xl',
        circle: 'rounded-full'
    };

    return (
        <div
            className={`${baseClasses} ${variantClasses[variant]} ${className}`}
            aria-hidden="true"
        />
    );
});

Skeleton.displayName = 'Skeleton';

export default Skeleton;
