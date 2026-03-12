/**
 * Reusable Badge component for severity indicators
 */

import React from 'react';

interface BadgeProps {
    children: React.ReactNode;
    severity?: 'high' | 'medium' | 'low';
    className?: string;
}

export default function Badge({ children, severity = 'low', className = '' }: BadgeProps) {
    const baseStyles =
        'inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold transition-colors duration-200';

    const severityStyles: Record<string, string> = {
        high: 'bg-danger-100 text-danger-700 dark:bg-danger-900/30 dark:text-danger-400',
        medium: 'bg-warning-100 text-warning-700 dark:bg-warning-900/30 dark:text-warning-400',
        low: 'bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400',
    };

    return (
        <span className={`${baseStyles} ${severityStyles[severity]} ${className}`}>
            {children}
        </span>
    );
}
