/**
 * Reusable Input component
 */

import React from 'react';

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
    error?: string;
    label?: string;
}

export default function Input({
    error,
    label,
    className = '',
    ...props
}: InputProps) {
    const baseStyles =
        'w-full px-4 py-2.5 rounded-lg border transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 bg-white dark:bg-gray-800 text-gray-900 dark:text-white placeholder-gray-400 dark:placeholder-gray-500';

    const errorStyles = error
        ? 'border-danger-500 focus:ring-danger-500 focus:border-danger-500'
        : 'border-gray-300 dark:border-gray-600';

    const disabledStyles = props.disabled ? 'opacity-50 cursor-not-allowed' : '';

    return (
        <div className="w-full">
            {label && (
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                    {label}
                </label>
            )}
            <input
                className={`${baseStyles} ${errorStyles} ${disabledStyles} ${className}`}
                {...props}
            />
            {error && (
                <p className="mt-1 text-sm text-danger-600">{error}</p>
            )}
        </div>
    );
}
